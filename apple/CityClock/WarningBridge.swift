import Foundation
import WebKit

/// Fetches the Met Office's public weather warnings feed for one region of the UK and hands it to the city, which reads it.
/// The feeds are listed at https://weather.metoffice.gov.uk/guides/rss
final class WarningBridge: NSObject, WKScriptMessageHandler {
    static let shared = WarningBridge()
    static let messageName = "cityWarn"
    private static let regions: Set<String> = ["os", "he", "gr", "st", "ta", "dg", "ni", "wl", "nw", "ne", "yh", "wm", "em", "ee", "sw", "se"]

    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        guard message.frameInfo.isMainFrame, let body = message.body as? [String: Any],
              let region = body["region"] as? String, Self.regions.contains(region) else { return }
        Task { @MainActor [weak web = message.webView] in
            let reply = ["region": region, "xml": await Self.feed(region)]   // empty when it could not be reached
            guard let data = try? JSONSerialization.data(withJSONObject: reply), let json = String(data: data, encoding: .utf8) else { return }
            _ = try? await web?.evaluateJavaScript("window.cityWarnings && cityWarnings(\(json)); true")
        }
    }

    private static func feed(_ region: String) async -> String {
        guard let url = URL(string: "https://weather.metoffice.gov.uk/public/data/PWSCache/WarningsRSS/Region/\(region)") else { return "" }
        var request = URLRequest(url: url, cachePolicy: .reloadRevalidatingCacheData, timeoutInterval: 20)
        request.setValue("application/rss+xml, application/xml", forHTTPHeaderField: "Accept")
        guard let (data, response) = try? await URLSession.shared.data(for: request),
              (response as? HTTPURLResponse)?.statusCode == 200, data.count < 1_000_000 else { return "" }
        return String(decoding: data, as: UTF8.self)
    }
}
