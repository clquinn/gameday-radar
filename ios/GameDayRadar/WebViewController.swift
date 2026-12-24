import UIKit
import WebKit
import UserNotifications

/// GameDay Radar for iPhone: the app's own site, full screen, with native touches
/// (pull down to refresh, swipe back, an offline screen, and outside links opening in Safari or their own apps).
final class WebViewController: UIViewController {
    private static let site = URL(string: "https://www.gamedayradarapp.com/app/")!
    private static let background = UIColor(red: 0.043, green: 0.059, blue: 0.078, alpha: 1)   // #0b0f14

    private var web: WKWebView!
    private let offline = UIStackView()
    private let spinner = UIActivityIndicatorView(style: .large)
    private var everLoaded = false

    override var preferredStatusBarStyle: UIStatusBarStyle { .lightContent }

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = Self.background
        buildWeb()
        buildOffline()
        spinner.color = .white
        spinner.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(spinner)
        NSLayoutConstraint.activate([spinner.centerXAnchor.constraint(equalTo: view.centerXAnchor),
                                     spinner.centerYAnchor.constraint(equalTo: view.centerYAnchor)])
        spinner.startAnimating()
        web.load(URLRequest(url: Self.site))
    }

    // MARK: - The app

    private func buildWeb() {
        let config = WKWebViewConfiguration()
        config.websiteDataStore = .default()            // keeps saved settings (TV services, favorites...)
        config.allowsInlineMediaPlayback = true
        // Lets the site know it's inside the iPhone app. Test runs never use up a TV listings lookup.
        let version = Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String ?? "1"
        config.applicationNameForUserAgent = "Mobile/15E148 GameDayRadariOS/\(version)"
            + (ProcessInfo.processInfo.arguments.contains("-ci") ? " GameDayRadarCI" : "")

        // Game alerts: the page asks for a reminder before kickoff, and the phone schedules it.
        config.userContentController.add(GameAlerts.handler(for: self), name: "gdr")

        web = WKWebView(frame: .zero, configuration: config)
        web.isOpaque = false
        web.backgroundColor = Self.background
        web.scrollView.backgroundColor = Self.background
        web.allowsBackForwardNavigationGestures = true   // swipe from the left edge to go back
        web.navigationDelegate = self
        web.uiDelegate = self
        web.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(web)
        // Clear of the notch / Dynamic Island and the home bar, like the Android app.
        NSLayoutConstraint.activate([
            web.topAnchor.constraint(equalTo: view.safeAreaLayoutGuide.topAnchor),
            web.bottomAnchor.constraint(equalTo: view.safeAreaLayoutGuide.bottomAnchor),
            web.leadingAnchor.constraint(equalTo: view.leadingAnchor),
            web.trailingAnchor.constraint(equalTo: view.trailingAnchor),
        ])

        // Pull down to refresh scores.
        let refresh = UIRefreshControl()
        refresh.tintColor = .white
        refresh.addTarget(self, action: #selector(pulledToRefresh(_:)), for: .valueChanged)
        web.scrollView.refreshControl = refresh
    }

    @objc private func pulledToRefresh(_ control: UIRefreshControl) {
        if everLoaded { web.reload() } else { web.load(URLRequest(url: Self.site)) }
        DispatchQueue.main.asyncAfter(deadline: .now() + 1) { control.endRefreshing() }
    }

    // MARK: - Offline screen

    private func buildOffline() {
        let title = UILabel()
        title.text = "You're offline"
        title.font = .boldSystemFont(ofSize: 22)
        title.textColor = .white
        let body = UILabel()
        body.text = "GameDay Radar needs the internet to show today's games. Check your connection and try again."
        body.font = .systemFont(ofSize: 15)
        body.textColor = UIColor(white: 0.75, alpha: 1)
        body.numberOfLines = 0
        body.textAlignment = .center
        let retry = UIButton(type: .system)
        retry.setTitle("Try again", for: .normal)
        retry.titleLabel?.font = .boldSystemFont(ofSize: 17)
        retry.addTarget(self, action: #selector(tryAgain), for: .touchUpInside)

        offline.axis = .vertical
        offline.alignment = .center
        offline.spacing = 14
        for part in [title, body, retry] as [UIView] { offline.addArrangedSubview(part) }
        offline.isHidden = true
        offline.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(offline)
        NSLayoutConstraint.activate([
            offline.centerYAnchor.constraint(equalTo: view.centerYAnchor),
            offline.leadingAnchor.constraint(equalTo: view.leadingAnchor, constant: 32),
            offline.trailingAnchor.constraint(equalTo: view.trailingAnchor, constant: -32),
        ])
    }

    @objc private func tryAgain() {
        offline.isHidden = true
        spinner.startAnimating()
        if everLoaded { web.reload() } else { web.load(URLRequest(url: Self.site)) }
    }

    private func showOffline() {
        spinner.stopAnimating()
        guard !everLoaded else { return }   // the site keeps working offline once it has loaded
        offline.isHidden = false
    }

    // Links that leave the app: streaming services, email, phone numbers, the App Store...
    private func openOutside(_ url: URL) {
        UIApplication.shared.open(url, options: [:], completionHandler: nil)
    }

    /// Runs a line of JavaScript on the page (used to tell it a reminder was set or removed).
    func tellPage(_ js: String) {
        web?.evaluateJavaScript(js, completionHandler: nil)
    }

    private func isOurSite(_ url: URL) -> Bool {
        guard url.scheme == "https", let host = url.host?.lowercased() else { return false }
        return host == "www.gamedayradarapp.com" || host == "gamedayradarapp.com"
    }
}

extension WebViewController: WKNavigationDelegate {
    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction,
                 decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        guard let url = action.request.url else { return decisionHandler(.cancel) }
        if url.scheme == "gamedayradar" { return decisionHandler(.cancel) }   // ad privacy: no ads on iPhone yet
        // Only steer the main page; maps, pictures and other parts of a page load as usual.
        guard action.targetFrame?.isMainFrame ?? true else { return decisionHandler(.allow) }
        if isOurSite(url) || url.scheme == "about" { return decisionHandler(.allow) }
        openOutside(url)
        decisionHandler(.cancel)
    }

    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
        everLoaded = true
        spinner.stopAnimating()
        offline.isHidden = true
    }

    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
        if (error as NSError).code == NSURLErrorCancelled { return }
        showOffline()
    }

    func webView(_ webView: WKWebView, didFail navigation: WKNavigation!, withError error: Error) {
        if (error as NSError).code == NSURLErrorCancelled { return }
        showOffline()
    }

    // If iOS stops the page in the background to save memory, bring it back.
    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        webView.reload()
    }
}

extension WebViewController: WKUIDelegate {
    // Links that open a new window (target="_blank"): our pages stay in the app, the rest open outside.
    func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration,
                 for action: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        if let url = action.request.url {
            if isOurSite(url) { webView.load(action.request) } else { openOutside(url) }
        }
        return nil
    }

    // The site's own alert / confirm boxes, shown as normal iPhone alerts.
    func webView(_ webView: WKWebView, runJavaScriptAlertPanelWithMessage message: String,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping () -> Void) {
        let alert = UIAlertController(title: nil, message: message, preferredStyle: .alert)
        alert.addAction(UIAlertAction(title: "OK", style: .default) { _ in completionHandler() })
        present(alert, animated: true)
    }

    func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void) {
        let alert = UIAlertController(title: nil, message: message, preferredStyle: .alert)
        alert.addAction(UIAlertAction(title: "Cancel", style: .cancel) { _ in completionHandler(false) })
        alert.addAction(UIAlertAction(title: "OK", style: .default) { _ in completionHandler(true) })
        present(alert, animated: true)
    }
}
