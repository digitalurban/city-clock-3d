import SwiftUI
import WebKit

/// Hosts the city in a WKWebView. Pages load from the custom `cityclock://` scheme rather than `file://`,
/// so ES modules, fetch() of the sound files and localStorage all behave exactly as they do on the web.
#if os(macOS)
import AppKit
typealias PlatformViewRepresentable = NSViewRepresentable
#else
typealias PlatformViewRepresentable = UIViewRepresentable
#endif

/// Opens a link in the default browser.
func openExternally(_ url: URL) {
    #if os(macOS)
    NSWorkspace.shared.open(url)
    #else
    UIApplication.shared.open(url)
    #endif
}

struct CityView: PlatformViewRepresentable {
    func makeCoordinator() -> Coordinator { Coordinator() }

    #if os(macOS)
    func makeNSView(context: Context) -> WKWebView { makeWebView(context: context) }
    func updateNSView(_ nsView: WKWebView, context: Context) {}
    #else
    func makeUIView(context: Context) -> WKWebView { makeWebView(context: context) }
    func updateUIView(_ uiView: WKWebView, context: Context) {}
    #endif

    func makeWebView(context: Context) -> WKWebView {
        let config = WKWebViewConfiguration()
        config.setURLSchemeHandler(BundleSchemeHandler(), forURLScheme: BundleSchemeHandler.scheme)
        config.userContentController.add(AlarmScheduler.shared, name: AlarmScheduler.messageName)
        config.userContentController.add(WidgetBridge.shared, name: WidgetBridge.messageName)
        #if os(macOS)
        config.userContentController.add(SaverController.shared, name: SaverController.messageName)
        #endif
        config.mediaTypesRequiringUserActionForPlayback = []
        #if os(iOS)
        config.allowsInlineMediaPlayback = true
        #endif
        config.websiteDataStore = .default()
        config.preferences.isElementFullscreenEnabled = false

        let web = WKWebView(frame: .zero, configuration: config)
        #if os(macOS)
        SaverController.shared.mainWeb = web
        web.setValue(false, forKey: "drawsBackground")   // let the window's sand colour show until the city draws
        #else
        web.isOpaque = false
        web.backgroundColor = UIColor(red: 0.93, green: 0.91, blue: 0.87, alpha: 1)
        web.scrollView.isScrollEnabled = false
        web.scrollView.bounces = false
        web.scrollView.contentInsetAdjustmentBehavior = .never
        #endif
        web.allowsLinkPreview = false
        web.navigationDelegate = context.coordinator
        web.uiDelegate = context.coordinator
        #if DEBUG
        if #available(iOS 16.4, macCatalyst 16.4, macOS 13.3, *) { web.isInspectable = true }   // Safari > Develop
        #endif
        web.load(URLRequest(url: URL(string: "\(BundleSchemeHandler.scheme)://app/index.html")!))
        return web
    }

    final class Coordinator: NSObject, WKNavigationDelegate, WKUIDelegate {
        /// Links to the outside world (credits, Open-Meteo, GitHub) open in the browser, not inside the app.
        func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
            if let url = action.request.url, url.scheme != BundleSchemeHandler.scheme, action.navigationType == .linkActivated {
                openExternally(url); decisionHandler(.cancel); return
            }
            decisionHandler(.allow)
        }
        func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration, for action: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
            if let url = action.request.url { openExternally(url) }
            return nil
        }
        /// If the web content process is ever killed (memory pressure), just reload the city.
        func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { webView.reload() }
    }
}

/// Serves files from the app bundle's `Web` folder for `cityclock://app/<path>`.
final class BundleSchemeHandler: NSObject, WKURLSchemeHandler {
    static let scheme = "cityclock"
    private let root = Bundle.main.resourceURL!.appendingPathComponent("Web", isDirectory: true)

    private static let types: [String: String] = [
        "html": "text/html", "js": "text/javascript", "mjs": "text/javascript", "css": "text/css", "json": "application/json",
        "png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "svg": "image/svg+xml", "webp": "image/webp",
        "mp3": "audio/mpeg", "m4a": "audio/mp4", "wav": "audio/wav", "mp4": "video/mp4", "woff2": "font/woff2",
    ]

    func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
        guard let url = task.request.url else { return }
        var path = url.path.removingPercentEncoding ?? url.path
        if path.isEmpty || path == "/" { path = "/index.html" }
        let file = root.appendingPathComponent(String(path.dropFirst())).standardizedFileURL
        guard file.path.hasPrefix(root.standardizedFileURL.path), let data = try? Data(contentsOf: file) else {
            let resp = HTTPURLResponse(url: url, statusCode: 404, httpVersion: "HTTP/1.1", headerFields: nil)!
            task.didReceive(resp); task.didFinish(); return
        }
        let ext = file.pathExtension.lowercased()
        let type = Self.types[ext] ?? "application/octet-stream"
        let cache = (ext == "html" || ext == "js" || ext == "mjs") ? "no-cache" : "public, max-age=3600"
        let headers = ["Content-Type": type, "Content-Length": String(data.count), "Access-Control-Allow-Origin": "*", "Cache-Control": cache]
        let resp = HTTPURLResponse(url: url, statusCode: 200, httpVersion: "HTTP/1.1", headerFields: headers)!
        task.didReceive(resp); task.didReceive(data); task.didFinish()
    }

    func webView(_ webView: WKWebView, stop task: WKURLSchemeTask) {}
}
