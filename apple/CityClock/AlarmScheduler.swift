import Foundation
import UserNotifications
import WebKit

/// Backs up the in-app alarm with a system notification, so it still goes off when the app is closed or the device is locked.
/// The web page posts `{ time: "07:00" or "", snooze: milliseconds since 1970 or 0 }` to `cityAlarm` whenever the alarm changes.
/// While the app is open the page rings the alarm itself (the street party), so the notification stays quiet.
final class AlarmScheduler: NSObject, WKScriptMessageHandler, UNUserNotificationCenterDelegate {
    static let shared = AlarmScheduler()
    static let messageName = "cityAlarm"
    private let dailyID = "city-alarm", snoozeID = "city-alarm-snooze", soundFile = "alarm-notify.caf"
    private var center: UNUserNotificationCenter { .current() }

    /// Call once at launch.
    func start() {
        center.delegate = self
        installSound()
    }

    /// Notification sounds must be at the top of the bundle or in Library/Sounds; ours is bundled in Web/sfx, so copy it across.
    private func installSound() {
        let fm = FileManager.default
        guard let source = Bundle.main.resourceURL?.appendingPathComponent("Web/sfx/\(soundFile)"),
              let library = fm.urls(for: .libraryDirectory, in: .userDomainMask).first else { return }
        let folder = library.appendingPathComponent("Sounds", isDirectory: true)
        let target = folder.appendingPathComponent(soundFile)
        guard !fm.fileExists(atPath: target.path) else { return }
        try? fm.createDirectory(at: folder, withIntermediateDirectories: true)
        try? fm.copyItem(at: source, to: target)
    }

    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        guard let body = message.body as? [String: Any] else { return }
        let time = body["time"] as? String ?? ""
        let snooze = (body["snooze"] as? NSNumber)?.doubleValue ?? 0
        center.removePendingNotificationRequests(withIdentifiers: [dailyID, snoozeID])
        center.removeDeliveredNotifications(withIdentifiers: [dailyID, snoozeID])
        let parts = time.split(separator: ":").compactMap { Int($0) }
        let snoozeDelay = snooze / 1000 - Date().timeIntervalSince1970
        guard parts.count == 2 || snoozeDelay > 1 else { return }

        // asks only the first time an alarm is set
        center.requestAuthorization(options: [.alert, .sound]) { granted, _ in
            guard granted else { return }
            DispatchQueue.main.async {
                if parts.count == 2 {
                    var at = DateComponents()
                    at.hour = parts[0]
                    at.minute = parts[1]
                    self.schedule(self.dailyID, "It's \(time)", UNCalendarNotificationTrigger(dateMatching: at, repeats: true))
                }
                if snoozeDelay > 1 {
                    self.schedule(self.snoozeID, "Snooze is over", UNTimeIntervalNotificationTrigger(timeInterval: snoozeDelay, repeats: false))
                }
            }
        }
    }

    private func schedule(_ id: String, _ title: String, _ trigger: UNNotificationTrigger) {
        let content = UNMutableNotificationContent()
        content.title = title
        content.body = "Your City Clock alarm is ringing."
        content.sound = UNNotificationSound(named: UNNotificationSoundName(rawValue: soundFile))
        center.add(UNNotificationRequest(identifier: id, content: content, trigger: trigger))
    }

    /// The app is open: the city rings the alarm, so show nothing on top of it.
    func userNotificationCenter(_ center: UNUserNotificationCenter, willPresent notification: UNNotification,
                                withCompletionHandler completionHandler: @escaping (UNNotificationPresentationOptions) -> Void) {
        completionHandler([])
    }
}
