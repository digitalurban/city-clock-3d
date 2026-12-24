import SwiftUI
#if os(iOS)
import AVFoundation
#endif

/// City Clock 3D: a living low-poly city whose people spell out the time.
/// The whole city is the web app in `Web/` (bundled, so it works offline), shown full screen in a WKWebView.
@main
struct CityClockApp: App {
    init() {
        AlarmScheduler.shared.start()
        #if os(iOS)
        // The alarm must be heard even with the ring/silent switch on silent; mixing keeps other audio (music, podcasts) playing.
        try? AVAudioSession.sharedInstance().setCategory(.playback, options: [.mixWithOthers])
        try? AVAudioSession.sharedInstance().setActive(true)
        // A clock is made to be left running: keep the screen on so the city (and the alarm) keeps going.
        UIApplication.shared.isIdleTimerDisabled = true
        #endif
    }

    var body: some Scene {
        #if os(macOS)
        // the native Mac app: it uses the same WebKit as Safari (the Catalyst one can't draw WebGL)
        WindowGroup {
            CityView()
                .ignoresSafeArea()
                .frame(minWidth: 820, minHeight: 560)
                .background(Color(red: 0.93, green: 0.91, blue: 0.87))
                .onAppear { MacClock.keepAwake() }
        }
        .defaultSize(width: 1280, height: 820)
        .windowStyle(.hiddenTitleBar)
        #else
        WindowGroup {
            CityView()
                .ignoresSafeArea()
                .statusBarHidden(true)
                .persistentSystemOverlays(.hidden)
                .background(Color(red: 0.93, green: 0.91, blue: 0.87))
                #if targetEnvironment(macCatalyst)
                .onAppear { MacWindow.configure() }
                #endif
        }
        #endif
    }
}

#if targetEnvironment(macCatalyst)
import UIKit
enum MacWindow {
    /// A roomy default window with a plain title bar on the Mac.
    static func configure() {
        for scene in UIApplication.shared.connectedScenes.compactMap({ $0 as? UIWindowScene }) {
            scene.sizeRestrictions?.minimumSize = CGSize(width: 820, height: 560)
            scene.titlebar?.titleVisibility = .hidden
            scene.titlebar?.toolbar = nil
        }
    }
}
#endif

#if os(macOS)
import AppKit
enum MacClock {
    static var activity: NSObjectProtocol?
    /// A clock is left running: stop the display sleeping while the app is open, like the iPhone version does.
    static func keepAwake() {
        if activity == nil { activity = ProcessInfo.processInfo.beginActivity(options: [.idleDisplaySleepDisabled, .userInitiated], reason: "City Clock is showing the time") }
    }
}
#endif
