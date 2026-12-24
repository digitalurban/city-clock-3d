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
    private var lastIdle = 0.0
    private var cityWindowOpen = false
    private var displayMaySleep = false
    private var unavailable = false      // locked, asleep, or macOS's own screen saver is running
    private var isRunning: Bool { !windows.isEmpty }

    // MARK: Launch

    func begin() {
        UserDefaults.standard.register(defaults: [Key.minutes: 0, Key.powerOnly: true, Key.dimLate: true, Key.sleepHours: 2])
        Timer.scheduledTimer(timeInterval: 5, target: self, selector: #selector(checkIdle), userInfo: nil, repeats: true)
        let work = NSWorkspace.shared.notificationCenter
        work.addObserver(self, selector: #selector(becameUnavailable), name: NSWorkspace.screensDidSleepNotification, object: nil)
        work.addObserver(self, selector: #selector(becameAvailable), name: NSWorkspace.screensDidWakeNotification, object: nil)
        work.addObserver(self, selector: #selector(becameUnavailable), name: NSWorkspace.sessionDidResignActiveNotification, object: nil)
        work.addObserver(self, selector: #selector(becameAvailable), name: NSWorkspace.sessionDidBecomeActiveNotification, object: nil)
        let all = DistributedNotificationCenter.default()
        all.addObserver(self, selector: #selector(becameUnavailable), name: Notification.Name("com.apple.screenIsLocked"), object: nil)
        all.addObserver(self, selector: #selector(becameAvailable), name: Notification.Name("com.apple.screenIsUnlocked"), object: nil)
        all.addObserver(self, selector: #selector(becameUnavailable), name: Notification.Name("com.apple.screensaver.didstart"), object: nil)
        all.addObserver(self, selector: #selector(becameAvailable), name: Notification.Name("com.apple.screensaver.didstop"), object: nil)
        NotificationCenter.default.addObserver(self, selector: #selector(screensChanged), name: NSApplication.didChangeScreenParametersNotification, object: nil)
    }

    /// The city window keeps the display awake, as a clock should; with it closed the Mac sleeps as normal.
    func cityWindow(open: Bool) {
        cityWindowOpen = open
        updateAwake()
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

    /// Seconds since the last key, click or movement anywhere on the Mac.
    private func idleSeconds() -> Double {
        guard let anyEvent = CGEventType(rawValue: ~0) else { return 0 }
        return CGEventSource.secondsSinceLastEventType(.combinedSessionState, eventType: anyEvent)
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
        lastIdle = 0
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
        let idle = idleSeconds(), running = Date().timeIntervalSince(startedAt)
        defer { lastIdle = idle }
        if running > 1.5, idle < lastIdle { stop(); return }      // the count went back to zero: a key, click or movement
        let hours = UserDefaults.standard.integer(forKey: Key.sleepHours)
        if hours > 0, running > Double(hours) * 3600, !displayMaySleep {
            displayMaySleep = true
            updateAwake()
        }
    }

    func stop() {
        guard isRunning else { return }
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
        setMainPaused(false)
        updateAwake()
        if let app = previousApp, app.processIdentifier != ProcessInfo.processInfo.processIdentifier { app.activate(options: []) }
        previousApp = nil
    }

    private func setMainPaused(_ paused: Bool) {
        mainWeb?.evaluateJavaScript("window.cityPause && window.cityPause(\(paused))", completionHandler: nil)
    }

    @objc private func becameUnavailable() { unavailable = true; stop() }
    @objc private func becameAvailable() { unavailable = false }
    @objc private func screensChanged() { stop() }

    // MARK: Messages from the page

    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        guard let body = message.body as? [String: Any] else { return }
        if body["start"] != nil { start() }          // the button in City Options
        if body["ready"] != nil { raiseCurtain() }   // the screen saver's own city is built and drawing
    }

    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { stop() }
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

    private var opensAtLogin: Binding<Bool> {
        Binding(get: { SMAppService.mainApp.status == .enabled },
                set: { on in
                    if on { try? SMAppService.mainApp.register() } else { try? SMAppService.mainApp.unregister() }
                })
    }

    var body: some Commands {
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
        }
    }
}
#endif
