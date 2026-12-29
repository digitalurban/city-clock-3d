import Foundation
import UserNotifications
import WebKit
#if os(iOS)
import UIKit
#else
import AppKit
#endif

/// Backs up the in-app alarm with a system one, so it still goes off when the app is closed or the device is locked.
///
/// - iOS and iPadOS 26 or later: a real alarm (AlarmKit), which rings until it is stopped, through Silent and Focus.
/// - Mac and earlier iOS: a run of notifications, one every half minute for four minutes, because a single banner is gone in seconds.
///
/// The page posts `{ time: "07:00" or "", snooze: milliseconds since 1970 or 0, hello: true on load, ringing: true as its party starts }`
/// to `cityAlarm`, with `ended: true` when Snooze or Dismiss was pressed there. While the app is open the page rings the alarm itself
/// (the street party) and says so once it can be heard; only then is the system one kept quiet.
/// On the Mac the app also keeps its own watch on the time: it brings the city forward, and rings by itself if the page does not.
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
    /// When the page last said the alarm can be heard, or somebody last answered it.
    private var handledAt = Date.distantPast
    #if os(macOS)
    private var checkedTo = Date(), dueAt = Date.distantPast
    private var watching: NSObjectProtocol?
    #endif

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
        #if os(macOS)
        // a timer in the common modes keeps going while a menu is open or a window is being dragged
        RunLoop.main.add(Timer(timeInterval: 1, target: self, selector: #selector(watchClock), userInfo: nil, repeats: true), forMode: .common)
        stayAwakeForAlarm()
        #endif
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
        if body["ringing"] as? Bool == true { handledAt = Date(); quieten(); return }
        if body["ended"] as? Bool == true { handledAt = Date() }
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
        #if os(macOS)
        stayAwakeForAlarm()
        #endif
        return task
    }

    private func bookNow(time: String, snooze: TimeInterval) async {
        let parts = time.split(separator: ":").compactMap { Int($0) }
        let at: (hour: Int, minute: Int)? = parts.count == 2 ? (parts[0], parts[1]) : nil
        let later: Date? = snooze - Date().timeIntervalSince1970 > 1 ? Date(timeIntervalSince1970: snooze) : nil
        #if os(iOS) && canImport(AlarmKit)
        if #available(iOS 26.0, *), await SystemAlarm.book(at: at, snooze: later) {
            await clearNotifications()
            await tellAllowed(true)
            return
        }
        #endif
        await clearNotifications()
        guard at != nil || later != nil else { return }
        // asks only the first time an alarm is set
        let allowed = (try? await center.requestAuthorization(options: [.alert, .sound])) == true
        await tellAllowed(allowed)
        guard allowed else { return }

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

    /// The page says so under the alarm if it can only ring while the app is open.
    @MainActor private func tellAllowed(_ allowed: Bool) {
        web?.evaluateJavaScript("window.cityAlarmAllowed && cityAlarmAllowed(\(allowed))", completionHandler: nil)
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
        #if os(macOS)
        if snoozeUntil <= Date().timeIntervalSince1970 { snoozeUntil = 0 }
        book()   // drops the rest of today's run of notifications and keeps tomorrow's
        #endif
    }

    #if os(macOS)
    /// Every second: has the alarm, or a snooze, come round since the last look? A Mac that was asleep rings up to ten minutes late.
    @objc @MainActor private func watchClock() {
        let now = Date(), from = checkedTo
        checkedTo = now
        let parts = time.split(separator: ":").compactMap { Int($0) }
        var due = Date.distantPast
        if parts.count == 2, let today = Calendar.current.date(bySettingHour: parts[0], minute: parts[1], second: 0, of: now), today <= now { due = today }
        if snoozeUntil > 0 {
            let later = Date(timeIntervalSince1970: snoozeUntil)
            if later <= now { due = max(due, later) }
        }
        guard due > from, now.timeIntervalSince(due) < 600 else { return }
        dueAt = due
        let saver = SaverController.shared
        saver.stop("the alarm")
        NSApp.activate(ignoringOtherApps: true)
        if saver.cityWindowOpen, let page = saver.mainWeb {
            if let window = page.window {
                if window.isMiniaturized { window.deminiaturize(nil) }
                window.makeKeyAndOrderFront(nil)
                window.orderFrontRegardless()
            }
            page.evaluateJavaScript("window.cityAlarmCheck && cityAlarmCheck()", completionHandler: nil)
        }
        // time for the page to be heard, or for somebody to answer
        Timer.scheduledTimer(timeInterval: 5, target: self, selector: #selector(ringPlainly), userInfo: nil, repeats: false)
    }

    /// No city window, or nothing heard from it: the app rings by itself, with a box to stop it.
    @objc @MainActor private func ringPlainly() {
        guard handledAt < dueAt else { return }
        handledAt = Date()
        var sound: NSSound?
        if let file = Bundle.main.resourceURL?.appendingPathComponent("Web/sfx/alarm.mp3") { sound = NSSound(contentsOf: file, byReference: true) }
        sound?.loops = true
        sound?.play()
        let box = NSAlert()
        box.messageText = time.isEmpty ? "City Clock alarm" : "City Clock alarm, \(time)"
        box.informativeText = "Your alarm is ringing."
        box.addButton(withTitle: "Stop")
        box.addButton(withTitle: "Snooze 9 Minutes")
        box.window.level = .floating
        let snoozed = box.runModal() == .alertSecondButtonReturn
        sound?.stop()
        handledAt = Date()
        if snoozed {
            Task { await self.snooze() }
        } else {
            snoozeUntil = 0
            tellPageToStop()
            book()
        }
    }

    /// With an alarm set, the system must not hold back the timer above to save power. The Mac may still go to sleep.
    private func stayAwakeForAlarm() {
        let wanted = !time.isEmpty || snoozeUntil > 0
        if wanted, watching == nil {
            watching = ProcessInfo.processInfo.beginActivity(options: .userInitiatedAllowingIdleSystemSleep, reason: "An alarm is set")
        } else if !wanted, let held = watching {
            ProcessInfo.processInfo.endActivity(held)
            watching = nil
        }
    }
    #endif

    private func tellPageToStop() {
        web?.evaluateJavaScript("window.cityNativeStop && cityNativeStop()", completionHandler: nil)
    }

    /// The app is open: if the city is ringing the alarm, show nothing on top of it. If it cannot be heard after a moment, let the notification through.
    func userNotificationCenter(_ center: UNUserNotificationCenter, willPresent notification: UNNotification,
                                withCompletionHandler completionHandler: @escaping (UNNotificationPresentationOptions) -> Void) {
        DispatchQueue.main.asyncAfter(deadline: .now() + 3) {
            let handled = Date().timeIntervalSince(self.handledAt) < 300
            completionHandler(handled ? [] : [.banner, .sound])
        }
    }

    /// Snooze, Stop, a tap or a swipe away: each ends today's run of notifications.
    func userNotificationCenter(_ center: UNUserNotificationCenter, didReceive response: UNNotificationResponse,
                                withCompletionHandler completionHandler: @escaping () -> Void) {
        let snoozed = response.actionIdentifier == snoozeAction, opened = response.actionIdentifier == UNNotificationDefaultActionIdentifier
        Task { @MainActor in
            self.handledAt = Date()
            if snoozed {
                await self.snooze()
            } else {
                self.snoozeUntil = 0
                if !opened { self.tellPageToStop() }
                await self.book().value
            }
            completionHandler()
        }
    }
}
