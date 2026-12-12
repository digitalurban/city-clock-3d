import SwiftUI

/// City Clock 3D: a living low-poly city whose people spell out the time.
/// The whole city is the web app in `Web/` (bundled, so it works offline), shown full screen in a WKWebView.
@main
struct CityClockApp: App {
    var body: some Scene {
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
