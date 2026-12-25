import SwiftUI
import WidgetKit

struct WeatherView: View {
    @Environment(\.widgetFamily) private var family
    let entry: WeatherEntry

    var body: some View {
        if let reading = entry.reading {
            let text = WeatherText(r: reading, place: entry.place)
            content(text).containerBackground(for: .widget) { Backdrop(scene: text.scene) }
        } else {
            VStack(alignment: .leading, spacing: 4) {
                Image(systemName: "antenna.radiowaves.left.and.right.slash")
                Text("Waiting for the weather").font(.caption.weight(.semibold))
            }
            .foregroundStyle(.white)
            .containerBackground(for: .widget) { Backdrop(scene: "scene-cloud") }
        }
    }

    #if os(iOS)
    @ViewBuilder private func content(_ t: WeatherText) -> some View {
        switch family {
        case .accessoryCircular: CircularView(t: t)
        case .accessoryRectangular: RectangularView(t: t)
        case .accessoryInline: Label("\(t.degrees(t.r.temp)) \(t.windLine)", systemImage: t.condition.symbol)
        case .systemMedium: MediumView(t: t)
        case .systemLarge: LargeView(t: t)
        default: SmallView(t: t)
        }
    }
    #else
    @ViewBuilder private func content(_ t: WeatherText) -> some View {
        switch family {
        case .systemMedium: MediumView(t: t)
        case .systemLarge: LargeView(t: t)
        default: SmallView(t: t)
        }
    }
    #endif
}

/// The bay, darkened on the left so the figures always read.
struct Backdrop: View {
    let scene: String
    var body: some View {
        ZStack {
            Color("WidgetBackground")
            GeometryReader { g in
                Image(scene).resizable().scaledToFill()
                    .frame(width: g.size.width, height: g.size.height, alignment: Alignment(horizontal: .trailing, vertical: .center)).clipped()
            }
            LinearGradient(colors: [.black.opacity(0.52), .black.opacity(0.24), .black.opacity(0.04)], startPoint: .topLeading, endPoint: .bottomTrailing)
        }
    }
}

private struct Shade: ViewModifier { func body(content: Content) -> some View { content.foregroundStyle(.white).shadow(color: .black.opacity(0.45), radius: 3, y: 1) } }
private extension View { func shaded() -> some View { modifier(Shade()) } }

/// Where, and when: the time is always there, because a widget can be a while behind.
private struct PlaceLine: View {
    let t: WeatherText
    var body: some View {
        HStack(spacing: 4) {
            if t.r.fromStation { Image(systemName: "antenna.radiowaves.left.and.right").font(.system(size: 9, weight: .bold)).accessibilityLabel("Your weather station") }
            Text(t.r.place).fontWeight(.bold).lineLimit(1)
            Text(t.clock).opacity(0.85).lineLimit(1).fixedSize()
        }
        .font(.system(size: 12))
    }
}

struct SmallView: View {
    let t: WeatherText
    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            PlaceLine(t: t)
            Text(t.degrees(t.r.temp, 1)).font(.system(size: 40, weight: .bold, design: .rounded)).minimumScaleFactor(0.7).lineLimit(1).padding(.top, 1)
            Text(t.condition.word).font(.system(size: 13, weight: .semibold)).lineLimit(1)
            Spacer(minLength: 2)
            Label(t.windLine, systemImage: "wind").labelStyle(Tight())
            Label(t.rainLine, systemImage: "drop.fill").labelStyle(Tight()).padding(.top, 2)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading).shaded()
    }
}

struct MediumView: View {
    let t: WeatherText
    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            PlaceLine(t: t)
            HStack(alignment: .center, spacing: 8) {
                Text(t.degrees(t.r.temp, 1)).font(.system(size: 44, weight: .bold, design: .rounded)).lineLimit(1).minimumScaleFactor(0.7)
                VStack(alignment: .leading, spacing: 1) {
                    Text(t.condition.word).font(.system(size: 14, weight: .semibold))
                    Text("High \(t.degrees(t.r.high)), low \(t.degrees(t.r.low))").font(.system(size: 12)).opacity(0.9)
                }.lineLimit(1)
            }.padding(.top, 1)
            Spacer(minLength: 2)
            HStack(spacing: 14) {
                Stat(symbol: "wind", value: t.windLine, note: "gusts \(t.speed(t.r.gust))")
                Stat(symbol: "drop.fill", value: t.rainLine, note: "today")
                Stat(symbol: "barometer", value: t.pressureLine, note: t.trendWord)
            }
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading).shaded()
    }
}

private struct Stat: View {
    let symbol: String, value: String, note: String
    var body: some View {
        VStack(alignment: .leading, spacing: 1) {
            HStack(spacing: 4) { Image(systemName: symbol).font(.system(size: 11, weight: .bold)); Text(value).font(.system(size: 13, weight: .bold)) }
            Text(note.isEmpty ? " " : note).font(.system(size: 11)).opacity(0.88)
        }.lineLimit(1).minimumScaleFactor(0.8)
    }
}

struct LargeView: View {
    let t: WeatherText
    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            PlaceLine(t: t)
            Text(t.degrees(t.r.temp, 1)).font(.system(size: 58, weight: .bold, design: .rounded)).lineLimit(1)
            Text(t.condition.word).font(.system(size: 17, weight: .semibold))
            Text("Feels like \(t.degrees(t.r.feels))").font(.system(size: 13)).opacity(0.92)
            Text("High \(t.degrees(t.r.high)), low \(t.degrees(t.r.low))").font(.system(size: 13)).opacity(0.92)
            Spacer(minLength: 8)
            VStack(spacing: 9) {
                HStack(alignment: .top) {
                    CompassDial(t: t).frame(width: 74, height: 74)
                    Spacer(minLength: 10)
                    Grid(alignment: .leading, horizontalSpacing: 14, verticalSpacing: 7) {
                        GridRow { Stat(symbol: "wind", value: t.windLine, note: "gusts \(t.speed(t.r.gust))"); Stat(symbol: "drop.fill", value: t.rainLine, note: "rain today") }
                        GridRow { Stat(symbol: "barometer", value: t.pressureLine, note: t.trendWord); if let w = t.waveLine { Stat(symbol: "water.waves", value: w, note: "waves nearby") } else { Stat(symbol: "humidity.fill", value: t.r.humidity.map { "\(Int($0.rounded()))%" } ?? "–", note: "humidity") } }
                    }
                }
                if t.r.temps.count > 3 { DayChart(temps: t.r.temps, rains: t.r.rains).frame(height: 38).accessibilityLabel("Temperature and rain over the last 24 hours") }
                HStack { Text("24 hours ago"); Spacer(); Text("Now") }.font(.system(size: 10)).opacity(0.85).padding(.top, -5)
            }
            .padding(10).background(.black.opacity(0.36), in: RoundedRectangle(cornerRadius: 14, style: .continuous))
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading).shaded()
    }
}

struct CompassDial: View {
    let t: WeatherText
    var body: some View {
        ZStack {
            Circle().strokeBorder(.white.opacity(0.55), lineWidth: 1.5)
            ForEach(0..<4, id: \.self) { i in
                Text(["N", "E", "S", "W"][i]).font(.system(size: 9, weight: .bold)).rotationEffect(.degrees(Double(i) * -90)).offset(y: -26).rotationEffect(.degrees(Double(i) * 90))
            }
            if let d = t.r.direction, (t.r.wind ?? 0) >= 1 {
                Image(systemName: "arrowtriangle.down.fill").font(.system(size: 10)).foregroundStyle(Color.accentColor).offset(y: -36).rotationEffect(.degrees(d))
            }
            VStack(spacing: -2) {
                Text(t.speed(t.r.wind)).font(.system(size: 20, weight: .bold, design: .rounded))
                Text(t.speedUnit).font(.system(size: 8, weight: .semibold)).opacity(0.85)
            }
        }
    }
}

/// Temperature as a line, rain as bars, on their own scales.
struct DayChart: View {
    let temps: [Double], rains: [Double]
    var body: some View {
        GeometryReader { g in
            let lo = temps.min() ?? 0, hi = max((temps.max() ?? 1), lo + 2), top = max(rains.max() ?? 0, 2), w = g.size.width, h = g.size.height
            ZStack(alignment: .bottomLeading) {
                ForEach(rains.indices, id: \.self) { i in
                    let bar = h * CGFloat(rains[i] / top)
                    RoundedRectangle(cornerRadius: 1).fill(Color(red: 0.55, green: 0.82, blue: 1)).frame(width: max(2, w / CGFloat(max(1, rains.count)) - 2), height: max(0, bar)).offset(x: w * CGFloat(i) / CGFloat(max(1, rains.count)))
                }
                Path { p in
                    for (i, v) in temps.enumerated() {
                        let pt = CGPoint(x: w * CGFloat(i) / CGFloat(max(1, temps.count - 1)), y: 3 + (h - 6) * CGFloat(1 - (v - lo) / (hi - lo)))
                        if i == 0 { p.move(to: pt) } else { p.addLine(to: pt) }
                    }
                }.stroke(Color.accentColor, style: StrokeStyle(lineWidth: 2.4, lineCap: .round, lineJoin: .round))
            }
        }
    }
}

private struct Tight: LabelStyle {
    func makeBody(configuration: Configuration) -> some View { HStack(spacing: 5) { configuration.icon.frame(width: 14); configuration.title }.font(.system(size: 12, weight: .bold)).lineLimit(1) }
}

#if os(iOS)
struct CircularView: View {
    let t: WeatherText
    var body: some View {
        let now = t.r.temp ?? 0, lo = min(t.r.low ?? now - 1, now), hi = max(t.r.high ?? now + 1, now, lo + 1)
        Gauge(value: now, in: lo...hi) { Image(systemName: t.condition.symbol) } currentValueLabel: { Text(t.degrees(now)) } minimumValueLabel: { Text(t.degrees(lo)) } maximumValueLabel: { Text(t.degrees(hi)) }
            .gaugeStyle(.accessoryCircular)
    }
}

struct RectangularView: View {
    let t: WeatherText
    var body: some View {
        VStack(alignment: .leading, spacing: 1) {
            Label("\(t.degrees(t.r.temp, 1)) \(t.condition.word)", systemImage: t.condition.symbol).font(.headline).widgetAccentable()
            Text("\(t.windLine), rain \(t.rainLine)")
            Text("\(t.r.place) at \(t.clock)").foregroundStyle(.secondary)
        }.lineLimit(1).frame(maxWidth: .infinity, alignment: .leading)
    }
}
#endif
