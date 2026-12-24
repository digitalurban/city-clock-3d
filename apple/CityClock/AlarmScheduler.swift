import Foundation
import UserNotifications
import WebKit
#if os(iOS)
import UIKit
#endif

/// Backs up the in-app alarm with a system one, so it still goes off when the app is closed or the device is locked.
///
/// - iOS and iPadOS 26 or later: a real alarm (AlarmKit), which rings until it is stopped, through Silent and Focus.
/// - Mac and earlier iOS: a run of notifications, one every half minute for four minutes, because a single banner is gone in seconds.
///
/// The page posts `{ time: "07:00" or "", snooze: milliseconds since 1970 or 0, hello: true on load, ringing: true as its party starts }`
/// to `cityAlarm`. While the app is open the page rings the alarm itself (the street party), so the system one is kept quiet.
final class AlarmScheduler: NSObject, WKScriptMessageHandler, UNUserNotificationCenterDelegate {
    static let shared = AlarmScheduler()
    static let messageName = "cityAlarm"
    nonisolated static let soundFile = "alarm-notify.caf"
    static let snoozeSeconds: TimeInterval = 9 * 60

    /// iOS keeps at most 64 pending notifications: 1 daily + 6 days x 7 repeats + 8 for a snooze = 51.
    private let ringEvery: TimeInterval = 30, rings = 8, daysAhead = 6
    private let prefix = "city-alarm", category = "city-alarm", snoozeAction = "snooze", stopAction = "stop"
    private var center: UNUserNotificationCenter { .current() }
    private weak var web: WKWebView?
    private var booking: Task<Void, Never>?

    private var time: String {
        get { UserDefaults.standard.string(forKey: "alarmTime") ?? "" }
        set { UserDefaults.standard.set(newValue, forKey: "alarmTime") }
    }
    /// Seconds since 1970, or 0. Kept here too, because Snooze can be pressed on the lock screen with the page not running.
    private var snoozeUntil: TimeInterval {
        get { UserDefaults.standard.double(forKey: "alarmSnooze") }
        set { UserDefaults.standard.set(newValue, forKey: "alarmSnooze") }
    }

    /// Call once at launch.
    func start() {
        center.delegate = self
        let snooze = UNNotificationAction(identifier: snoozeAction, title: "Snooze", options: [])
        let stop = UNNotificationAction(identifier: stopAction, title: "Stop", options: [.destructive])
        center.setNotificationCategories([UNNotificationCategory(identifier: category, actions: [snooze, stop],
                                                                 intentIdentifiers: [], options: [.customDismissAction])])
        installSound()
        #if os(iOS)
        NotificationCenter.default.addObserver(forName: UIApplication.didBecomeActiveNotification, object: nil, queue: .main) { [weak self] _ in
            Task { @MainActor in self?.opened() }
        }
        #endif
    }

    /// Alarm sounds must be at the top of the bundle or in Library/Sounds; ours is bundled in Web/sfx, so copy it across.
    private func installSound() {
        let fm = FileManager.default
        guard let source = Bundle.main.resourceURL?.appendingPathComponent("Web/sfx/\(Self.soundFile)"),
              let library = fm.urls(for: .libraryDirectory, in: .userDomainMask).first else { return }
        let folder = library.appendingPathComponent("Sounds", isDirectory: true)
        let target = folder.appendingPathComponent(Self.soundFile)
        guard !fm.fileExists(atPath: target.path) else { return }
        try? fm.createDirectory(at: folder, withIntermediateDirectories: true)
        try? fm.copyItem(at: source, to: target)
    }

    // MARK: - The page

    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        guard let body = message.body as? [String: Any] else { return }
        web = message.webView
        if body["ringing"] as? Bool == true { quieten(); return }
        time = body["time"] as? String ?? ""
        if body["hello"] as? Bool == true {
            tellPage()   // a page that has just loaded knows nothing of a snooze pressed on the lock screen
        } else {
            snoozeUntil = ((body["snooze"] as? NSNumber)?.doubleValue ?? 0) / 1000
        }
        book()
    }

    private func tellPage() {
        guard snoozeUntil > Date().timeIntervalSince1970 else { return }
        web?.evaluateJavaScript("window.cityNativeSnooze && cityNativeSnooze(\(Int(snoozeUntil * 1000)))", completionHandler: nil)
    }

    /// Opening the app answers a run of notifications: drop the rest of it and book the next ones.
    private func opened() {
        tellPage()
        center.getDeliveredNotifications { [weak self] all in
            guard let self, all.contains(where: { $0.request.identifier.hasPrefix(self.prefix) }) else { return }
            DispatchQueue.main.async { self.book() }
        }
    }

    // MARK: - Booking

    /// Clears whatever is booked and books the alarm and any snooze afresh. One at a time, in order.
    @discardableResult
    private func book() -> Task<Void, Never> {
        let before = booking, time = self.time, snooze = snoozeUntil
        let task = Task { [weak self] in
            await before?.value
            await self?.bookNow(time: time, snooze: snooze)
        }
        booking = task
        return task
    }

    private func bookNow(time: String, snooze: TimeInterval) async {
        let parts = time.split(separator: ":").compactMap { Int($0) }
        let at: (hour: Int, minute: Int)? = parts.count == 2 ? (parts[0], parts[1]) : nil
        let later: Date? = snooze - Date().timeIntervalSince1970 > 1 ? Date(timeIntervalSince1970: snooze) : nil
        #if os(iOS) && canImport(AlarmKit)
        if #available(iOS 26.0, *), await SystemAlarm.book(at: at, snooze: later) {
            await clearNotifications()
            return
        }
        #endif
        await clearNotifications()
        guard at != nil || later != nil else { return }
        // asks only the first time an alarm is set
        guard (try? await center.requestAuthorization(options: [.alert, .sound])) == true else { return }

        if let at {
            let title = "It's \(time)"
            var parts = DateComponents()
            parts.hour = at.hour
            parts.minute = at.minute
            await notify("daily", title, UNCalendarNotificationTrigger(dateMatching: parts, repeats: true))
            // the follow-ups are dated, so that Stop can end today's without losing tomorrow's
            var from = Date()
            for day in 0..<daysAhead {
                guard let next = Calendar.current.nextDate(after: from, matching: parts, matchingPolicy: .nextTime) else { break }
                await followUps("day\(day)", title, after: next)
                from = next
            }
        }
        if let later {
            await notify("snooze", "Snooze is over", dated(later))
            await followUps("snooze", "Snooze is over", after: later)
        }
    }

    private func followUps(_ id: String, _ title: String, after first: Date) async {
        for n in 1..<rings { await notify("\(id)-\(n)", title, dated(first.addingTimeInterval(Double(n) * ringEvery))) }
    }

    private func dated(_ date: Date) -> UNNotificationTrigger {
        UNCalendarNotificationTrigger(dateMatching: Calendar.current.dateComponents([.year, .month, .day, .hour, .minute, .second], from: date), repeats: false)
    }

    private func notify(_ id: String, _ title: String, _ trigger: UNNotificationTrigger) async {
        let content = UNMutableNotificationContent()
        content.title = title
        content.body = "Your City Clock alarm is ringing."
        content.sound = UNNotificationSound(named: UNNotificationSoundName(rawValue: Self.soundFile))
        content.categoryIdentifier = category
        content.threadIdentifier = prefix
        try? await center.add(UNNotificationRequest(identifier: "\(prefix)-\(id)", content: content, trigger: trigger))
    }

    private func clearNotifications() async {
        let pending = await center.pendingNotificationRequests().map(\.identifier).filter { $0.hasPrefix(prefix) }
        center.removePendingNotificationRequests(withIdentifiers: pending)
        let shown = await center.deliveredNotifications().map(\.request.identifier).filter { $0.hasPrefix(prefix) }
        center.removeDeliveredNotifications(withIdentifiers: shown)
    }

    // MARK: - Ringing

    /// Snooze pressed outside the app.
    func snooze() async {
        snoozeUntil = Date().timeIntervalSince1970 + Self.snoozeSeconds
        await book().value
        await MainActor.run { tellPage() }
    }

    /// The page has started its party, so the system alarm would only ring over the top of it.
    private func quieten() {
        #if os(iOS) && canImport(AlarmKit)
        if #available(iOS 26.0, *) { Task { await SystemAlarm.quieten() } }
        #endif
    }

    /// The app is open: the city rings the alarm, so show nothing on top of it.
    func userNotificationCenter(_ center: UNUserNotificationCenter, willPresent notification: UNNotification,
                                withCompletionHandler completionHandler: @escaping (UNNotificationPresentationOptions) -> Void) {
        completionHandler([])
    }

    /// Snooze, Stop, a tap or a swipe away: each ends today's run of notifications.
    func userNotificationCenter(_ center: UNUserNotificationCenter, didReceive response: UNNotificationResponse,
                                withCompletionHandler completionHandler: @escaping () -> Void) {
        let snoozed = response.actionIdentifier == snoozeAction
        Task { @MainActor in
            if snoozed {
                await self.snooze()
            } else {
                self.snoozeUntil = 0
                await self.book().value
            }
            completionHandler()
        }
    }
}
