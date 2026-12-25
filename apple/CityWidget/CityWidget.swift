import SwiftUI
import WidgetKit

struct WeatherEntry: TimelineEntry {
    let date: Date
    let reading: Reading?
    let place: WidgetPlace
}

struct WeatherProvider: TimelineProvider {
    func placeholder(in context: Context) -> WeatherEntry { WeatherEntry(date: Date(), reading: .sample, place: WidgetPlace()) }

    func getSnapshot(in context: Context, completion: @escaping (WeatherEntry) -> Void) {
        let place = WidgetPlace.load()
        if context.isPreview { completion(WeatherEntry(date: Date(), reading: Self.saved() ?? .sample, place: place)); return }
        Task { completion(WeatherEntry(date: Date(), reading: await Self.fresh(place), place: place)) }
    }

    /// Asks again in half an hour: 48 a day, which is within what iOS allows a widget. The time of the reading is always shown.
    func getTimeline(in context: Context, completion: @escaping (Timeline<WeatherEntry>) -> Void) {
        let place = WidgetPlace.load()
        Task {
            let new = await WeatherService.reading(for: place)
            if let new { Self.keep(new) }
            let entry = WeatherEntry(date: Date(), reading: new ?? Self.saved(), place: place)
            completion(Timeline(entries: [entry], policy: .after(Date().addingTimeInterval(new == nil ? 15 * 60 : 30 * 60))))
        }
    }

    private static func fresh(_ place: WidgetPlace) async -> Reading? {
        if let new = await WeatherService.reading(for: place) { keep(new); return new }
        return saved()
    }
    private static func keep(_ r: Reading) { if let d = try? JSONEncoder().encode(r) { WidgetPlace.store.set(d, forKey: "reading") } }
    private static func saved() -> Reading? { WidgetPlace.store.data(forKey: "reading").flatMap { try? JSONDecoder().decode(Reading.self, from: $0) } }
}

struct CityWeatherWidget: Widget {
    static var families: [WidgetFamily] {
        #if os(iOS)
        return [.systemSmall, .systemMedium, .systemLarge, .accessoryCircular, .accessoryRectangular, .accessoryInline]
        #else
        return [.systemSmall, .systemMedium, .systemLarge]
        #endif
    }
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: "CityWeather", provider: WeatherProvider()) { entry in WeatherView(entry: entry) }
            .configurationDisplayName("City Weather")
            .description("The weather in your city, from your own station if you have one, over the bay and its lighthouse.")
            .supportedFamilies(Self.families)
    }
}

@main
struct CityWidgetBundle: WidgetBundle {
    var body: some Widget { CityWeatherWidget() }
}
