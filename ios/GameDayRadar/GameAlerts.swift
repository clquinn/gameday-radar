import UIKit
import WebKit
import UserNotifications

/// Game alerts: a reminder on the phone 15 minutes before a game starts.
/// The page sends  {cmd:"remind", id, title, body, at}  (at = kickoff, in milliseconds since 1970),
/// {cmd:"unremind", id}  or  {cmd:"list"}, and gets an answer through window.gdrAlerts(...).
enum GameAlerts {
    static let lead: TimeInterval = 15 * 60
    private static let prefix = "game-"

    static func handler(for page: WebViewController) -> WKScriptMessageHandler { Handler(page: page) }

    private final class Handler: NSObject, WKScriptMessageHandler {
        weak var page: WebViewController?
        init(page: WebViewController) { self.page = page }

        func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
            guard let msg = message.body as? [String: Any], let cmd = msg["cmd"] as? String else { return }
            let id = (msg["id"] as? String).map { String($0.prefix(120)) } ?? ""
            switch cmd {
            case "remind":
                let title = String((msg["title"] as? String ?? "Game starting soon").prefix(120))
                let body = String((msg["body"] as? String ?? "").prefix(240))
                let at = (msg["at"] as? Double) ?? (msg["at"] as? NSNumber)?.doubleValue ?? 0
                remind(id: id, title: title, body: body, kickoff: Date(timeIntervalSince1970: at / 1000))
            case "unremind":
                UNUserNotificationCenter.current().removePendingNotificationRequests(withIdentifiers: [prefix + id])
                answer("unremind", id, ok: true)
            case "list":
                UNUserNotificationCenter.current().getPendingNotificationRequests { reqs in
                    let ids = reqs.map(\.identifier).filter { $0.hasPrefix(prefix) }.map { String($0.dropFirst(prefix.count)) }
                    let json = (try? JSONSerialization.data(withJSONObject: ids)).flatMap { String(data: $0, encoding: .utf8) } ?? "[]"
                    DispatchQueue.main.async { self.page?.tellPage("window.gdrAlerts&&window.gdrAlerts('list',\(json))") }
                }
            default: break
            }
        }

        private func remind(id: String, title: String, body: String, kickoff: Date) {
            let fire = kickoff.addingTimeInterval(-lead)
            guard !id.isEmpty, fire.timeIntervalSinceNow > 5 else { return answer("remind", id, ok: false, why: "soon") }
            let center = UNUserNotificationCenter.current()
            center.requestAuthorization(options: [.alert, .sound]) { granted, _ in
                guard granted else { return self.answer("remind", id, ok: false, why: "off") }
                let content = UNMutableNotificationContent()
                content.title = title
                content.body = body
                content.sound = .default
                let trigger = UNTimeIntervalNotificationTrigger(timeInterval: fire.timeIntervalSinceNow, repeats: false)
                center.add(UNNotificationRequest(identifier: prefix + id, content: content, trigger: trigger)) { err in
                    self.answer("remind", id, ok: err == nil)
                }
            }
        }

        private func answer(_ what: String, _ id: String, ok: Bool, why: String = "") {
            let safeId = id.replacingOccurrences(of: "\\", with: "").replacingOccurrences(of: "'", with: "")
            DispatchQueue.main.async {
                self.page?.tellPage("window.gdrAlerts&&window.gdrAlerts('\(what)','\(safeId)',\(ok),'\(why)')")
            }
        }
    }
}

/// Shows a game alert even while the app is open.
final class AlertPresenter: NSObject, UNUserNotificationCenterDelegate {
    static let shared = AlertPresenter()
    func userNotificationCenter(_ center: UNUserNotificationCenter, willPresent notification: UNNotification,
                                withCompletionHandler done: @escaping (UNNotificationPresentationOptions) -> Void) {
        done([.banner, .sound])
    }
}
