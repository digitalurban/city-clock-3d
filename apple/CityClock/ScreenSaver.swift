#if os(macOS)
import AppKit
import IOKit.ps
import IOKit.pwr_mgt
import ServiceManagement
import SwiftUI
import WebKit

/// Screen saver mode: when the Mac has been idle for a while the city fills the screen, and any key, click or movement
/// brings the desktop back. It works inside the app because true .saver bundles can't be sold on the Mac App Store.
/// It is off until the user turns it on in the Screen Saver menu, and it does not lock the Mac.
@MainActor
final class SaverController: NSObject, WKScriptMessageHandler, WKNavigationDelegate {
    static let shared = SaverController()
    static let messageName = "citySaver"

    enum Key {
        static let minutes = "saverMinutes"          // 0 = never
        static let powerOnly = "saverPowerOnly"
        static let dimLate = "saverDimLate"
        static let sleepHours = "saverSleepHours"    // let the display sleep after this long, 0 = never
        static let lastEnd = "saverLastEnd"          // why it last ended, shown in the menu
    }

    /// The city in the ordinary window, paused while the screen saver is up so only one city is drawn.
    weak var mainWeb: WKWebView?

    private var windows: [NSWindow] = []
    private var saverWeb: WKWebView?
    private var curtain: NSView?
    private var previousApp: NSRunningApplication?
    private var keyMonitor: Any?
    private var watchTimer: Timer?
    private var awake: NSObjectProtocol?
    private var startedAt = Date.distantPast
    private var mouseAnchor: NSPoint?
    private var webRestarts = 0
    private(set) var cityWindowOpen = false
    private var cityWindowOccluded = false
    private var displayMaySleep = false
    private var unavailable = false      // locked, asleep, or macOS's own screen saver is running
    private var isRunning: Bool { !windows.isEmpty }

    // MARK: Launch

    func begin() {
        UserDefaults.standard.register(defaults: [Key.minutes: 0, Key.powerOnly: true, Key.dimLate: true, Key.sleepHours: 2])
        Timer.scheduledTimer(timeInterval: 5, target: self, selector: #selector(checkIdle), userInfo: nil, repeats: true)
        let work = NSWorkspace.shared.notificationCenter
        work.addObserver(self, selector: #selector(becameUnavailable(_:)), name: NSWorkspace.screensDidSleepNotification, object: nil)
        work.addObserver(self, selector: #selector(becameAvailable(_:)), name: NSWorkspace.screensDidWakeNotification, object: nil)
        work.addObserver(self, selector: #selector(becameUnavailable(_:)), name: NSWorkspace.sessionDidResignActiveNotification, object: nil)
        work.addObserver(self, selector: #selector(becameAvailable(_:)), name: NSWorkspace.sessionDidBecomeActiveNotification, object: nil)
        let all = DistributedNotificationCenter.default()
        all.addObserver(self, selector: #selector(becameUnavailable(_:)), name: Notification.Name("com.apple.screenIsLocked"), object: nil)
        all.addObserver(self, selector: #selector(becameAvailable(_:)), name: Notification.Name("com.apple.screenIsUnlocked"), object: nil)
        all.addObserver(self, selector: #selector(becameUnavailable(_:)), name: Notification.Name("com.apple.screensaver.didstart"), object: nil)
        all.addObserver(self, selector: #selector(becameAvailable(_:)), name: Notification.Name("com.apple.screensaver.didstop"), object: nil)
        NotificationCenter.default.addObserver(self, selector: #selector(screensChanged), name: NSApplication.didChangeScreenParametersNotification, object: nil)
        NotificationCenter.default.addObserver(self, selector: #selector(windowOcclusionChanged(_:)), name: NSWindow.didChangeOcclusionStateNotification, object: nil)
        NotificationCenter.default.addObserver(self, selector: #selector(windowOcclusionChanged(_:)), name: NSWindow.didMiniaturizeNotification, object: nil)
        NotificationCenter.default.addObserver(self, selector: #selector(windowOcclusionChanged(_:)), name: NSWindow.didDeminiaturizeNotification, object: nil)
    }

    /// Pause WebGL cleanly whenever the main macOS window is minimized or fully occluded behind other apps (saves GPU & battery).
    @objc private func windowOcclusionChanged(_ note: Notification) {
        guard let w = mainWeb?.window, (note.object as? NSWindow) === w else { return }
        cityWindowOccluded = w.isMiniaturized || !w.occlusionState.contains(.visible)
        setMainPaused(!cityWindowOpen || cityWindowOccluded || isRunning)
    }

    /// The city window keeps the display awake, as a clock should; with it closed the Mac sleeps as normal.
    func cityWindow(open: Bool) {
        cityWindowOpen = open
        if open { cityWindowOccluded = false }
        setMainPaused(!open || cityWindowOccluded || isRunning)     // a closed or hidden window must not burn GPU
        updateAwake()
    }

    /// Trigger a quick JS helper in the main city window (used by native macOS menu shortcuts).
    func runCityJS(_ js: String) {
        mainWeb?.evaluateJavaScript(js, completionHandler: nil)
    }

    private func updateAwake() {
        let want = !displayMaySleep && (cityWindowOpen || isRunning)
        if want, awake == nil {
            awake = ProcessInfo.processInfo.beginActivity(options: [.idleDisplaySleepDisabled, .userInitiated], reason: "City Clock is showing the time")
        } else if !want, let held = awake {
            ProcessInfo.processInfo.endActivity(held)
            awake = nil
        }
    }

    // MARK: When to start

    /// What a person does, by name. Asking for "any event" also counts events the system sends itself in the background,
    /// which ended the screen saver with nobody there.
    private static let presses: [(CGEventType, String)] = [
        (.keyDown, "a key was pressed"), (.flagsChanged, "a key was pressed"), (.leftMouseDown, "a click"),
        (.rightMouseDown, "a click"), (.otherMouseDown, "a click"), (.scrollWheel, "a scroll"),
    ]

    private func seconds(since type: CGEventType) -> Double {
        CGEventSource.secondsSinceLastEventType(.combinedSessionState, eventType: type)
    }

    /// Seconds since the last key, click, scroll or movement anywhere on the Mac.
    private func idleSeconds() -> Double {
        let moves: [CGEventType] = [.mouseMoved, .leftMouseDragged, .rightMouseDragged]
        return (Self.presses.map { $0.0 } + moves).map { seconds(since: $0) }.min() ?? 0
    }

    @objc private func checkIdle() {
        let idle = idleSeconds()
        if !isRunning, displayMaySleep, idle < 10 {   // someone is back after the display was allowed to sleep
            displayMaySleep = false
            updateAwake()
        }
        let settings = UserDefaults.standard, minutes = settings.integer(forKey: Key.minutes)
        guard !isRunning, !unavailable, !displayMaySleep, minutes > 0, idle >= Double(minutes) * 60 else { return }
        if settings.bool(forKey: Key.powerOnly), !onMainsPower() { return }
        if somethingIsPlaying() { return }
        start()
    }

    private func onMainsPower() -> Bool {
        guard let info = IOPSCopyPowerSourcesInfo()?.takeRetainedValue(),
              let source = IOPSGetProvidingPowerSourceType(info)?.takeUnretainedValue() else { return true }
        return (source as String) == "AC Power"
    }

    /// Another app is holding the display awake: a film, a call or a presentation. Leave it alone.
    private func somethingIsPlaying() -> Bool {
        var result: Unmanaged<CFDictionary>?
        guard IOPMCopyAssertionsByProcess(&result) == kIOReturnSuccess,
              let byProcess = result?.takeRetainedValue() as? [NSNumber: [[String: Any]]] else { return false }
        let ours = ProcessInfo.processInfo.processIdentifier
        let kinds: Set<String> = ["PreventUserIdleDisplaySleep", "NoDisplaySleepAssertion"]
        return byProcess.contains { pid, held in
            pid.int32Value != ours && held.contains { kinds.contains($0["AssertType"] as? String ?? "") }
        }
    }

    // MARK: Start and stop

    func start() {
        guard !isRunning, let main = NSScreen.main ?? NSScreen.screens.first else { return }
        previousApp = NSWorkspace.shared.frontmostApplication
        setMainPaused(true)

        for screen in NSScreen.screens {
            let window = SaverWindow(contentRect: screen.frame, styleMask: .borderless, backing: .buffered, defer: false)
            window.isReleasedWhenClosed = false
            window.level = .screenSaver
            window.collectionBehavior = [.canJoinAllSpaces, .fullScreenAuxiliary, .stationary, .ignoresCycle]
            window.backgroundColor = .black
            window.hasShadow = false
            window.setFrame(screen.frame, display: false)
            if screen == main { addCity(to: window) }     // the other screens go black
            window.alphaValue = 0
            window.orderFrontRegardless()
            windows.append(window)
            NSAnimationContext.runAnimationGroup { context in
                context.duration = 0.9
                window.animator().alphaValue = 1
            }
        }
        NSApp.activate(ignoringOtherApps: true)
        windows.first { $0.screen == main }?.makeKeyAndOrderFront(nil)
        NSCursor.hide()
        // keys shouldn't reach the city or beep; the watch timer below is what ends the screen saver
        keyMonitor = NSEvent.addLocalMonitorForEvents(matching: [.keyDown, .keyUp]) { (_: NSEvent) -> NSEvent? in nil }

        startedAt = Date()
        mouseAnchor = nil
        webRestarts = 0
        updateAwake()
        watchTimer = Timer.scheduledTimer(timeInterval: 0.15, target: self, selector: #selector(watch), userInfo: nil, repeats: true)
        Timer.scheduledTimer(timeInterval: 15, target: self, selector: #selector(raiseCurtain), userInfo: nil, repeats: false)
    }

    private func addCity(to window: NSWindow) {
        let config = WKWebViewConfiguration()
        config.setURLSchemeHandler(BundleSchemeHandler(), forURLScheme: BundleSchemeHandler.scheme)
        config.mediaTypesRequiringUserActionForPlayback = []
        config.websiteDataStore = .default()      // same place, decorations and alarm as the main window
        config.userContentController.add(self, name: Self.messageName)

        let bounds = NSRect(origin: .zero, size: window.frame.size)
        let container = NSView(frame: bounds)
        let web = WKWebView(frame: bounds, configuration: config)
        web.autoresizingMask = [.width, .height]
        web.navigationDelegate = self
        container.addSubview(web)
        let cover = NSView(frame: bounds)         // stays black until the city has been built
        cover.autoresizingMask = [.width, .height]
        cover.wantsLayer = true
        cover.layer?.backgroundColor = NSColor.black.cgColor
        container.addSubview(cover)
        window.contentView = container
        saverWeb = web
        curtain = cover

        let dim = UserDefaults.standard.bool(forKey: Key.dimLate) ? "1" : "0"
        web.load(URLRequest(url: URL(string: "\(BundleSchemeHandler.scheme)://app/index.html?saver=1&dim=\(dim)")!))
    }

    @objc private func raiseCurtain() {
        guard let cover = curtain else { return }
        curtain = nil
        NSAnimationContext.runAnimationGroup({ context in
            context.duration = 1.6
            cover.animator().alphaValue = 0
        }, completionHandler: { cover.removeFromSuperview() })
    }

    /// Several times a second: has anything been touched? Also lets the display sleep once the city has been up long enough.
    @objc private func watch() {
        let running = Date().timeIntervalSince(startedAt), grace = 1.5      // time to let go of the menu, keys and mouse
        guard running > grace else { return }
        if let press = Self.presses.first(where: { seconds(since: $0.0) < running - grace }) { stop(press.1); return }
        let mouse = NSEvent.mouseLocation
        guard let anchor = mouseAnchor else { mouseAnchor = mouse; return }
        if hypot(mouse.x - anchor.x, mouse.y - anchor.y) > 5 { stop("the mouse moved"); return }     // ignores a nudge of the desk
        let hours = UserDefaults.standard.integer(forKey: Key.sleepHours)
        if hours > 0, running > Double(hours) * 3600, !displayMaySleep {
            displayMaySleep = true
            updateAwake()
        }
    }

    func stop(_ reason: String) {
        guard isRunning else { return }
        let ran = Int(Date().timeIntervalSince(startedAt))
        UserDefaults.standard.set("\(reason), after \(ran / 60) min \(ran % 60) s", forKey: Key.lastEnd)
        watchTimer?.invalidate()
        watchTimer = nil
        if let monitor = keyMonitor { NSEvent.removeMonitor(monitor) }
        keyMonitor = nil
        saverWeb?.configuration.userContentController.removeScriptMessageHandler(forName: Self.messageName)
        saverWeb?.navigationDelegate = nil
        saverWeb?.stopLoading()
        saverWeb?.loadHTMLString("", baseURL: nil)    // stops the drawing and any sound at once
        saverWeb = nil
        curtain = nil
        for window in windows { window.orderOut(nil); window.contentView = nil; window.close() }
        windows = []
        NSCursor.unhide()
        setMainPaused(!cityWindowOpen)
        updateAwake()
        if let app = previousApp, app.processIdentifier != ProcessInfo.processInfo.processIdentifier { app.activate(options: []) }
        previousApp = nil
    }

    private func setMainPaused(_ paused: Bool) {
        mainWeb?.evaluateJavaScript("window.cityPause && window.cityPause(\(paused))", completionHandler: nil)
    }

    @objc private func becameUnavailable(_ note: Notification) {
        unavailable = true
        // macOS's own screen saver simply covers ours; a locked or sleeping screen has no use for it
        if note.name.rawValue != "com.apple.screensaver.didstart" { stop("the screen locked or slept") }
    }
    @objc private func becameAvailable(_ note: Notification) { unavailable = false }
    /// Sent for brightness and colour changes too, so end only if a screen was really added, removed or resized.
    @objc private func screensChanged() {
        guard isRunning else { return }
        let now = NSScreen.screens.map { $0.frame }, ours = windows.map { $0.frame }
        if now.count != ours.count || now.contains(where: { !ours.contains($0) }) { stop("the displays changed") }
    }

    // MARK: Messages from the page

    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        guard let body = message.body as? [String: Any] else { return }
        if body["start"] != nil { start() }          // the button in City Options
        if body["ready"] != nil { raiseCurtain() }   // the screen saver's own city is built and drawing
    }

    /// The Mac ran short of memory and closed the city: build it again, twice at most.
    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        guard isRunning, webView === saverWeb else { return }
        webRestarts += 1
        if webRestarts > 2 { stop("the Mac ran short of memory") } else { webView.reload() }
    }
}

/// Borderless windows refuse the keyboard unless told otherwise.
final class SaverWindow: NSWindow {
    override var canBecomeKey: Bool { true }
    override var canBecomeMain: Bool { true }
}

final class CityAppDelegate: NSObject, NSApplicationDelegate {
    func applicationDidFinishLaunching(_ notification: Notification) {
        SaverController.shared.begin()
        // opened at login just to stand by as a screen saver: don't put the city window up too
        let event = NSAppleEventManager.shared().currentAppleEvent
        if event?.eventID == AEEventID(kAEOpenApplication),
           event?.paramDescriptor(forKeyword: AEKeyword(keyAEPropData))?.enumCodeValue == OSType(keyAELaunchedAsLogInItem) {
            DispatchQueue.main.async { NSApp.windows.filter { $0.canBecomeMain }.forEach { $0.close() } }
        }
    }
    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { false }
}

/// The Screen Saver menu.
struct SaverCommands: Commands {
    @AppStorage(SaverController.Key.minutes) private var minutes = 0
    @AppStorage(SaverController.Key.powerOnly) private var powerOnly = true
    @AppStorage(SaverController.Key.dimLate) private var dimLate = true
    @AppStorage(SaverController.Key.sleepHours) private var sleepHours = 2
    @AppStorage(SaverController.Key.lastEnd) private var lastEnd = ""

    private var opensAtLogin: Binding<Bool> {
        Binding(get: { SMAppService.mainApp.status == .enabled },
                set: { on in
                    if on { try? SMAppService.mainApp.register() } else { try? SMAppService.mainApp.unregister() }
                })
    }

    var body: some Commands {
        CommandMenu("City") {
            Button("Toggle Photo Mode") { SaverController.shared.runCityJS("window.cityClock && window.cityClock.setPhotoMode(!document.body.classList.contains('clean-ui'))") }
                .keyboardShortcut("p", modifiers: [.command, .shift])
            Button("Toggle City Tour") { SaverController.shared.runCityJS("window.cityClock && window.cityClock.toggleTour()") }
                .keyboardShortcut("t", modifiers: [.command, .shift])
            Button("Toggle High Quality (HQ)") { SaverController.shared.runCityJS("window.cityClock && window.cityClock.toggleHQ()") }
                .keyboardShortcut("h", modifiers: [.command, .shift])
            Divider()
            Button("Reload City") { SaverController.shared.mainWeb?.reload() }
                .keyboardShortcut("r", modifiers: [.command])
        }
        CommandMenu("Screen Saver") {
            Button("Start Now") { SaverController.shared.start() }
                .keyboardShortcut("s", modifiers: [.command, .shift])
            Divider()
            Picker("Start When Idle", selection: $minutes) {
                Text("Never").tag(0)
                Text("After 5 Minutes").tag(5)
                Text("After 10 Minutes").tag(10)
                Text("After 20 Minutes").tag(20)
            }
            Picker("Let the Display Sleep", selection: $sleepHours) {
                Text("After 1 Hour").tag(1)
                Text("After 2 Hours").tag(2)
                Text("After 4 Hours").tag(4)
                Text("Never").tag(0)
            }
            Divider()
            Toggle("Only on Mains Power", isOn: $powerOnly)
            Toggle("Dim Late at Night", isOn: $dimLate)
            Toggle("Open City Clock at Login", isOn: opensAtLogin)
            if !lastEnd.isEmpty {
                Divider()
                Text("Last ended: \(lastEnd)")
            }
        }
    }
}
#endif
