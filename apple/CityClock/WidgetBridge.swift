import WebKit
import WidgetKit

/// Hears from the city which place and weather station it is set to, and passes them on to the widgets.
final class WidgetBridge: NSObject, WKScriptMessageHandler {
    static let shared = WidgetBridge()
    static let messageName = "cityWidget"

    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        guard message.frameInfo.isMainFrame, let body = message.body as? [String: Any],
              let lat = (body["lat"] as? NSNumber)?.doubleValue, let lon = (body["lon"] as? NSNumber)?.doubleValue else { return }
        var place = WidgetPlace()
        place.lat = lat
        place.lon = lon
        place.name = body["name"] as? String ?? "City"
        place.tz = body["tz"] as? String ?? ""
        place.station = body["station"] as? String ?? ""
        place.key = body["key"] as? String ?? ""
        place.mph = (body["mph"] as? NSNumber)?.boolValue ?? place.mph
        place.fahrenheit = (body["fahrenheit"] as? NSNumber)?.boolValue ?? place.fahrenheit
        guard place != WidgetPlace.load() else { return }
        place.save()
        WidgetPlace.store.removeObject(forKey: "reading")   // the last reading was for somewhere else
        WidgetCenter.shared.reloadAllTimelines()
    }
}
