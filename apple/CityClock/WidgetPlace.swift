import Foundation

/// Where the city is, and which weather station feeds it. The app writes this whenever the setting changes and the
/// weather widgets read it, through a container that only the two of them share. It never leaves the device.
struct WidgetPlace: Codable, Equatable {
    var lat = 51.5074
    var lon = -0.1278
    var name = "London"
    var tz = ""
    var station = ""          // a Weather Underground station ID, if one is connected
    var key = ""              // and the owner's own API key
    var mph = Locale.current.identifier.hasPrefix("en_GB") || Locale.current.identifier.hasPrefix("en_US")
    var fahrenheit = Locale.current.identifier.hasPrefix("en_US")

    #if os(macOS)
    static let group = "NAHN2KD3Q8.org.digitalurban.cityclock3d"          // Mac apps share by team ID
    #else
    static let group = "group.org.digitalurban.cityclock3d"
    #endif
    static var store: UserDefaults { UserDefaults(suiteName: group) ?? .standard }

    static func load() -> WidgetPlace {
        guard let data = store.data(forKey: "place"), let place = try? JSONDecoder().decode(WidgetPlace.self, from: data) else { return WidgetPlace() }
        return place
    }
    func save() { if let data = try? JSONEncoder().encode(self) { Self.store.set(data, forKey: "place") } }

    var timeZone: TimeZone { TimeZone(identifier: tz) ?? .current }
}
