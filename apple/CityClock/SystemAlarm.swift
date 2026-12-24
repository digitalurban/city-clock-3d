#if os(iOS) && canImport(AlarmKit)
import ActivityKit
import AlarmKit
import AppIntents
import SwiftUI

/// The real system alarm on iOS and iPadOS 26 or later: full screen when locked, ringing until stopped or snoozed.
@available(iOS 26.0, *)
enum SystemAlarm {
    private static let dailyID = UUID(uuidString: "C17C10C0-0000-4000-8000-000000000001")!

    /// Replaces whatever is booked. False if the user has not allowed alarms, or booking failed: the caller then uses notifications.
    static func book(at: (hour: Int, minute: Int)?, snooze: Date?) async -> Bool {
        let manager = AlarmManager.shared
        for alarm in (try? manager.alarms) ?? [] { try? manager.cancel(id: alarm.id) }
        guard at != nil || snooze != nil else { return true }
        do {
            // asks only the first time an alarm is set
            guard try await manager.requestAuthorization() == .authorized else { return false }
            if let at {
                let time = Alarm.Schedule.Relative.Time(hour: at.hour, minute: at.minute)
                let everyDay: [Locale.Weekday] = [.monday, .tuesday, .wednesday, .thursday, .friday, .saturday, .sunday]
                try await schedule(dailyID, .relative(.init(time: time, repeats: .weekly(everyDay))), "City Clock alarm")
            }
            if let snooze { try await schedule(UUID(), .fixed(snooze), "City Clock: snooze is over") }
            return true
        } catch {
            for alarm in (try? manager.alarms) ?? [] { try? manager.cancel(id: alarm.id) }
            return false
        }
    }

    private static func schedule(_ id: UUID, _ when: Alarm.Schedule, _ title: LocalizedStringResource) async throws {
        let snooze = AlarmButton(text: "Snooze", textColor: .white, systemImageName: "zzz")
        let alert: AlarmPresentation.Alert
        if #available(iOS 26.1, *) {
            alert = .init(title: title, secondaryButton: snooze, secondaryButtonBehavior: .custom)
        } else {
            alert = .init(title: title, stopButton: AlarmButton(text: "Stop", textColor: .white, systemImageName: "stop.circle"),
                          secondaryButton: snooze, secondaryButtonBehavior: .custom)
        }
        let look = AlarmAttributes<CityAlarmMetadata>(presentation: AlarmPresentation(alert: alert), metadata: CityAlarmMetadata(),
                                                      tintColor: Color(red: 0.88, green: 0.48, blue: 0.24))
        let setup = AlarmManager.AlarmConfiguration<CityAlarmMetadata>(
            countdownDuration: nil, schedule: when, attributes: look, stopIntent: nil,
            secondaryIntent: SnoozeCityAlarm(), sound: .named(AlarmScheduler.soundFile))
        _ = try await AlarmManager.shared.schedule(id: id, configuration: setup)
    }

    /// Stops an alarm that is ringing now or in the next few seconds (the page and the system do not start on the same instant).
    static func quieten() async {
        for _ in 0..<12 {
            for alarm in (try? AlarmManager.shared.alarms) ?? [] where alarm.state == .alerting { try? AlarmManager.shared.stop(id: alarm.id) }
            try? await Task.sleep(nanoseconds: 500_000_000)
        }
    }
}

@available(iOS 26.0, *)
struct CityAlarmMetadata: AlarmMetadata {}

/// The Snooze button on the alarm.
@available(iOS 26.0, *)
struct SnoozeCityAlarm: LiveActivityIntent {
    static let title: LocalizedStringResource = "Snooze City Clock alarm"
    static let isDiscoverable = false
    func perform() async throws -> some IntentResult {
        await AlarmScheduler.shared.snooze()
        return .result()
    }
}
#endif
