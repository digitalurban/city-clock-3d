import Foundation

/// One look at the weather: the station's own readings where there is one, and Open-Meteo for the sky and the rest.
struct Reading: Codable {
    var at = Date()
    var place = "London"
    var fromStation = false
    var temp: Double?
    var feels: Double?
    var high: Double?
    var low: Double?
    var wind: Double?          // km/h
    var gust: Double?
    var direction: Double?     // where it blows from, in degrees
    var pressure: Double?      // hPa
    var trend: Double?         // hPa over three hours
    var rain: Double?          // mm since midnight
    var rate: Double?          // mm an hour
    var humidity: Double?
    var code = 3               // WMO weather code
    var isDay = true
    var lowSun = false         // within about 45 minutes of sunrise or sunset
    var temps: [Double] = []   // the last 24 hours
    var rains: [Double] = []
    var waves: Double?         // metres, at the nearest sea

    static var sample: Reading {
        var r = Reading()
        r.temp = 17.9; r.feels = 17; r.high = 19; r.low = 11; r.wind = 18; r.gust = 32; r.direction = 225; r.pressure = 1014.6; r.trend = -0.8
        r.rain = 3.6; r.rate = 0; r.humidity = 68; r.code = 2; r.waves = 0.6
        r.temps = (0..<25).map { 14 + 4 * sin((Double($0) - 7) / 24 * 2 * .pi) }
        r.rains = (0..<25).map { $0 == 5 || $0 == 6 ? 1.2 : $0 == 7 ? 0.6 : 0 }
        return r
    }
}

enum WeatherService {
    private static func get<T: Decodable>(_ url: String, as type: T.Type) async -> T? {
        guard let url = URL(string: url) else { return nil }
        var request = URLRequest(url: url, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 12)
        request.setValue("application/json", forHTTPHeaderField: "Accept")
        guard let (data, response) = try? await URLSession.shared.data(for: request), (response as? HTTPURLResponse)?.statusCode == 200 else { return nil }
        return try? JSONDecoder().decode(T.self, from: data)
    }

    // Open-Meteo
    private struct Forecast: Decodable {
        struct Current: Decodable {
            var time: Double?, weather_code: Double?, temperature_2m: Double?, apparent_temperature: Double?, relative_humidity_2m: Double?, precipitation: Double?
            var pressure_msl: Double?, wind_speed_10m: Double?, wind_direction_10m: Double?, wind_gusts_10m: Double?, is_day: Double?, cloud_cover: Double?
        }
        struct Hourly: Decodable { var temperature_2m: [Double?]?, precipitation: [Double?]?, pressure_msl: [Double?]? }
        struct Daily: Decodable { var temperature_2m_max: [Double?]?, temperature_2m_min: [Double?]?, precipitation_sum: [Double?]?, sunrise: [Double?]?, sunset: [Double?]? }
        var current: Current?, hourly: Hourly?, daily: Daily?
    }
    private struct Marine: Decodable {
        struct Current: Decodable { var wave_height: Double? }
        var current: Current?
    }
    // Weather Underground
    private struct Station: Decodable {
        struct Metric: Decodable { var temp: Double?, heatIndex: Double?, windChill: Double?, windSpeed: Double?, windGust: Double?, pressure: Double?, precipRate: Double?, precipTotal: Double? }
        struct Observation: Decodable { var epoch: Double?, neighborhood: String?, humidity: Double?, winddir: Double?, metric: Metric? }
        var observations: [Observation]?
    }

    static func reading(for place: WidgetPlace) async -> Reading? {
        let here = String(format: "latitude=%.4f&longitude=%.4f", locale: Locale(identifier: "en_US_POSIX"), place.lat, place.lon)
        async let sky = get("https://api.open-meteo.com/v1/forecast?\(here)&current=weather_code,temperature_2m,apparent_temperature,relative_humidity_2m,precipitation,pressure_msl,wind_speed_10m,wind_direction_10m,wind_gusts_10m,is_day,cloud_cover&hourly=temperature_2m,precipitation,pressure_msl&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,sunrise,sunset&past_hours=24&forecast_hours=1&forecast_days=1&timeformat=unixtime&timezone=auto", as: Forecast.self)
        async let sea = get("https://marine-api.open-meteo.com/v1/marine?\(here)&current=wave_height", as: Marine.self)
        async let own = station(place)
        let (forecast, marine, observation) = await (sky, sea, own)

        guard forecast?.current != nil || observation != nil else { return nil }
        var r = Reading()
        r.place = place.name
        r.waves = marine?.current?.wave_height
        var cloud = 100.0
        if let c = forecast?.current {
            r.at = c.time.map { Date(timeIntervalSince1970: $0) } ?? Date()
            r.temp = c.temperature_2m; r.feels = c.apparent_temperature; r.humidity = c.relative_humidity_2m; r.rate = c.precipitation
            r.pressure = c.pressure_msl; r.wind = c.wind_speed_10m; r.direction = c.wind_direction_10m; r.gust = c.wind_gusts_10m
            r.code = Int(c.weather_code ?? 3); r.isDay = (c.is_day ?? 1) > 0.5; cloud = c.cloud_cover ?? 100
        }
        if let h = forecast?.hourly {
            r.temps = (h.temperature_2m ?? []).compactMap { $0 }
            r.rains = (h.precipitation ?? []).map { $0 ?? 0 }
            let p = (h.pressure_msl ?? []).compactMap { $0 }
            if p.count > 4 { r.trend = p[p.count - 1] - p[p.count - 4] }
        }
        if let d = forecast?.daily {
            r.high = d.temperature_2m_max?.first ?? nil; r.low = d.temperature_2m_min?.first ?? nil; r.rain = d.precipitation_sum?.first ?? nil
            let now = Date().timeIntervalSince1970
            for t in [d.sunrise?.first ?? nil, d.sunset?.first ?? nil].compactMap({ $0 }) where abs(t - now) < 2700 { r.lowSun = true }
        }
        if let o = observation, let m = o.metric {
            r.fromStation = true
            if let t = o.epoch { r.at = Date(timeIntervalSince1970: t) }
            if let t = m.temp {
                r.temp = t
                r.feels = t < 10 ? (m.windChill ?? t) : t > 26 ? (m.heatIndex ?? t) : t
                r.high = max(r.high ?? t, t); r.low = min(r.low ?? t, t)
            }
            r.wind = m.windSpeed ?? r.wind; r.gust = m.windGust ?? r.gust; r.direction = o.winddir ?? r.direction
            r.pressure = m.pressure ?? r.pressure; r.rain = m.precipTotal ?? r.rain; r.humidity = o.humidity ?? r.humidity
            // the gauge decides whether it is raining; snow stays with the forecast
            if let rate = m.precipRate {
                r.rate = rate
                let wet = (51...67).contains(r.code) || (80...82).contains(r.code), snowy = (71...77).contains(r.code) || (85...86).contains(r.code), storm = r.code >= 95
                if rate > 0.1, !snowy, !storm { r.code = rate < 0.5 ? 53 : rate < 4 ? 63 : 65 } else if rate <= 0.1, wet { r.code = cloud < 25 ? 0 : 3 }
            }
        }
        return r
    }

    /// The station's latest report, if it has made one in the last hour or so.
    private static func station(_ place: WidgetPlace) async -> Station.Observation? {
        guard !place.station.isEmpty, !place.key.isEmpty,
              let id = place.station.addingPercentEncoding(withAllowedCharacters: .alphanumerics), let key = place.key.addingPercentEncoding(withAllowedCharacters: .alphanumerics),
              let s = await get("https://api.weather.com/v2/pws/observations/current?stationId=\(id)&format=json&units=m&numericPrecision=decimal&apiKey=\(key)", as: Station.self),
              let o = s.observations?.first, o.metric != nil else { return nil }
        if let t = o.epoch, Date().timeIntervalSince1970 - t > 65 * 60 { return nil }
        return o
    }
}

/// Words, pictures and units.
struct WeatherText {
    let r: Reading
    let place: WidgetPlace

    var condition: (word: String, symbol: String, scene: String) {
        switch r.code {
        case 0, 1: return ("Clear", r.isDay ? "sun.max.fill" : "moon.stars.fill", "day")
        case 2: return (r.isDay ? "Sunny spells" : "Broken cloud", r.isDay ? "cloud.sun.fill" : "cloud.moon.fill", "day")
        case 3: return ("Cloudy", "cloud.fill", "cloud")
        case 45, 48: return ("Fog", "cloud.fog.fill", "fog")
        case 51...57: return ("Drizzle", "cloud.drizzle.fill", "rain")
        case 61, 63, 66, 80, 81: return ("Rain", "cloud.rain.fill", "rain")
        case 65, 67, 82: return ("Heavy rain", "cloud.heavyrain.fill", "storm")
        case 71...77, 85, 86: return ("Snow", "cloud.snow.fill", "snow")
        case 95...99: return ("Thunderstorm", "cloud.bolt.rain.fill", "storm")
        default: return ("Cloudy", "cloud.fill", "cloud")
        }
    }
    /// The picture of the bay that suits the weather and the light.
    var scene: String {
        let s = condition.scene
        if !r.isDay && !r.lowSun { return s == "fog" ? "scene-fog" : "scene-night" }
        if r.lowSun && (s == "day" || s == "cloud") { return "scene-dusk" }
        return "scene-\(s)"
    }
    func degrees(_ c: Double?, _ places: Int = 0) -> String {
        guard let c else { return "–" }
        let v = place.fahrenheit ? c * 1.8 + 32 : c
        let text = String(format: "%.\(places)f", v)
        return (Double(text) == 0 ? text.replacingOccurrences(of: "-", with: "") : text) + "°"
    }
    func speed(_ k: Double?) -> String { k.map { "\(Int((place.mph ? $0 * 0.6214 : $0).rounded()))" } ?? "–" }
    var speedUnit: String { place.mph ? "mph" : "km/h" }
    var compass: String {
        guard let d = r.direction, (r.wind ?? 0) >= 1 else { return "" }
        return ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][Int((d / 45).rounded()) % 8]
    }
    var windLine: String { (r.wind ?? 0) < 1 && r.wind != nil ? "Calm" : [compass, speed(r.wind), speedUnit].filter { !$0.isEmpty }.joined(separator: " ") }
    var rainLine: String { r.rain.map { place.fahrenheit ? String(format: "%.2f in", $0 / 25.4) : String(format: "%.1f mm", $0) } ?? "–" }
    var pressureLine: String { r.pressure.map { place.fahrenheit ? String(format: "%.2f in", $0 / 33.8639) : "\(Int($0.rounded())) hPa" } ?? "–" }
    var trendSymbol: String { guard let t = r.trend, abs(t) >= 0.5 else { return "arrow.right" }; return t > 0 ? "arrow.up.right" : "arrow.down.right" }
    var trendWord: String { guard let t = r.trend else { return "" }; return abs(t) < 0.5 ? "steady" : t > 0 ? "rising" : "falling" }
    var waveLine: String? { r.waves.map { place.fahrenheit ? String(format: "%.0f ft", $0 * 3.281) : String(format: "%.1f m", $0) } }
    /// When the reading was taken, in the city's own time.
    var clock: String {
        let f = DateFormatter(); f.timeZone = place.timeZone; f.timeStyle = .short; f.dateStyle = .none
        return f.string(from: r.at)
    }
}
