package com.gamedayradar.app;

import android.Manifest;
import android.annotation.SuppressLint;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.res.Configuration;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.util.Log;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.webkit.GeolocationPermissions;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;

import androidx.activity.ComponentActivity;
import androidx.activity.OnBackPressedCallback;
import androidx.activity.result.ActivityResultLauncher;
import androidx.activity.result.contract.ActivityResultContracts;
import androidx.annotation.NonNull;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;

import com.google.android.gms.ads.AdListener;
import com.google.android.gms.ads.AdRequest;
import com.google.android.gms.ads.AdSize;
import com.google.android.gms.ads.AdView;
import com.google.android.gms.ads.LoadAdError;
import com.google.android.gms.ads.MobileAds;
import com.google.android.ump.ConsentInformation;
import com.google.android.ump.ConsentRequestParameters;
import com.google.android.ump.UserMessagingPlatform;

/**
 * GameDay Radar for Android: the app's own site on top, one banner ad underneath.
 * The banner has its own strip, so it never covers the app. No full-screen ads.
 */
public class MainActivity extends ComponentActivity {
    private static final String TAG = "GameDayRadar";
    private static final Uri SITE = Uri.parse(BuildConfig.SITE);

    private FrameLayout webHolder;
    private FrameLayout adHolder;
    private LinearLayout offline;
    private WebView web;
    private AdView banner;
    private ConsentInformation consent;
    private boolean adsStarted;
    private boolean loadFailed;

    private String geoOrigin;
    private GeolocationPermissions.Callback geoCallback;
    private final ActivityResultLauncher<String> askLocation =
            registerForActivityResult(new ActivityResultContracts.RequestPermission(), this::answerLocation);

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
        WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView()).setAppearanceLightStatusBars(false);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(getColor(R.color.bg));
        webHolder = new FrameLayout(this);
        adHolder = new FrameLayout(this);
        adHolder.setVisibility(View.GONE);
        root.addView(webHolder, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1));
        root.addView(adHolder, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        // Keep the app and the banner clear of the status bar, camera cutout, navigation bar and keyboard.
        ViewCompat.setOnApplyWindowInsetsListener(root, (v, insets) -> {
            Insets i = insets.getInsets(WindowInsetsCompat.Type.systemBars()
                    | WindowInsetsCompat.Type.displayCutout() | WindowInsetsCompat.Type.ime());
            v.setPadding(i.left, i.top, i.right, i.bottom);
            return WindowInsetsCompat.CONSUMED;
        });
        setContentView(root);

        createWeb();
        buildOffline();
        if (state == null || web.restoreState(state) == null) web.loadUrl(BuildConfig.SITE);

        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                // Close an open screen in the app first (Settings, Where to watch, ...).
                web.evaluateJavascript("!!(window.gdrBack && window.gdrBack())", closed -> {
                    if ("true".equals(closed)) return;
                    if (web.canGoBack()) web.goBack();
                    else moveTaskToBack(true);
                });
            }
        });
        askConsentThenShowAds();
    }

    // ---------------------------------------------------------------- the app

    @SuppressLint("SetJavaScriptEnabled")
    private void createWeb() {
        web = new WebView(this);
        web.setBackgroundColor(getColor(R.color.bg));
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);       // saved settings (provider, favorites, ...)
        s.setGeolocationEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setUserAgentString(s.getUserAgentString() + " GameDayRadarAndroid/" + BuildConfig.VERSION_NAME
                // Emulator tests never use up a TV listings lookup.
                + (BuildConfig.DEBUG && getIntent().getBooleanExtra("ci", false) ? " GameDayRadarCI" : ""));

        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                Uri u = r.getUrl();
                if ("gamedayradar".equals(u.getScheme())) {
                    if ("ad-privacy".equals(u.getHost())) {
                        UserMessagingPlatform.showPrivacyOptionsForm(MainActivity.this, e -> {
                            tellSiteAboutAdPrivacy();
                            if (consent.canRequestAds()) startAds();
                            else { dropBanner(); adHolder.setVisibility(View.GONE); }
                        });
                    }
                    return true;
                }
                if ("https".equals(u.getScheme()) && SITE.getHost().equals(u.getHost())) return false;
                // Anything else (streaming services, email, ...) opens outside the app.
                try {
                    startActivity(new Intent(Intent.ACTION_VIEW, u).addCategory(Intent.CATEGORY_BROWSABLE));
                } catch (ActivityNotFoundException | SecurityException e) {
                    Log.w(TAG, "Nothing can open " + u.getScheme());
                }
                return true;
            }

            @Override
            public void onPageStarted(WebView v, String url, android.graphics.Bitmap icon) {
                loadFailed = false;
            }

            @Override
            public void onReceivedError(WebView v, WebResourceRequest r, WebResourceError e) {
                if (r.isForMainFrame()) showOffline();
            }

            @Override
            public void onReceivedHttpError(WebView v, WebResourceRequest r, WebResourceResponse e) {
                if (r.isForMainFrame() && e.getStatusCode() >= 500) showOffline();
            }

            @Override
            public void onPageFinished(WebView v, String url) {
                if (!loadFailed) offline.setVisibility(View.GONE);
                Log.i(TAG, "page finished, failed=" + loadFailed);
                tellSiteAboutAdPrivacy();
            }

            @Override
            public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
                webHolder.removeView(v);
                v.destroy();
                createWeb();
                web.loadUrl(BuildConfig.SITE);
                return true;
            }
        });

        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onGeolocationPermissionsShowPrompt(String origin, GeolocationPermissions.Callback cb) {
                if (!SITE.getHost().equals(Uri.parse(origin).getHost())) {
                    cb.invoke(origin, false, false);
                } else if (checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED) {
                    cb.invoke(origin, true, false);
                } else {
                    geoOrigin = origin;
                    geoCallback = cb;
                    askLocation.launch(Manifest.permission.ACCESS_COARSE_LOCATION);
                }
            }
        });
        webHolder.addView(web, 0, new FrameLayout.LayoutParams(-1, -1));
    }

    private void answerLocation(boolean allowed) {
        if (geoCallback != null) geoCallback.invoke(geoOrigin, allowed, false);
        geoCallback = null;
    }

    private void buildOffline() {
        offline = new LinearLayout(this);
        offline.setOrientation(LinearLayout.VERTICAL);
        offline.setGravity(Gravity.CENTER);
        offline.setBackgroundColor(getColor(R.color.bg));
        offline.setClickable(true);
        TextView t = new TextView(this);
        t.setText(R.string.offline);
        t.setTextColor(Color.WHITE);
        t.setTextSize(17);
        t.setGravity(Gravity.CENTER);
        t.setPadding(48, 0, 48, 48);
        Button b = new Button(this);
        b.setText(R.string.retry);
        b.setOnClickListener(v -> web.loadUrl(BuildConfig.SITE));
        offline.addView(t);
        offline.addView(b, new LinearLayout.LayoutParams(-2, -2));
        offline.setVisibility(View.GONE);
        webHolder.addView(offline, new FrameLayout.LayoutParams(-1, -1));
    }

    private void showOffline() {
        loadFailed = true;
        offline.setVisibility(View.VISIBLE);
    }

    // ---------------------------------------------------------------- the banner ad

    /** Where the law requires it, Google's consent message is shown before any ad loads. */
    private void askConsentThenShowAds() {
        consent = UserMessagingPlatform.getConsentInformation(this);
        consent.requestConsentInfoUpdate(this, new ConsentRequestParameters.Builder().build(),
                () -> UserMessagingPlatform.loadAndShowConsentFormIfRequired(this, e -> {
                    if (e != null) Log.w(TAG, "consent form: " + e.getMessage());
                    tellSiteAboutAdPrivacy();
                    startAds();
                }),
                e -> {
                    Log.w(TAG, "consent info: " + e.getMessage());
                    startAds();   // only goes ahead if consent from an earlier visit still allows ads
                });
    }

    private void tellSiteAboutAdPrivacy() {
        boolean needed = consent != null && consent.getPrivacyOptionsRequirementStatus()
                == ConsentInformation.PrivacyOptionsRequirementStatus.REQUIRED;
        web.evaluateJavascript("window.gdrAdPrivacy && window.gdrAdPrivacy(" + needed + ")", null);
    }

    private void startAds() {
        if (adsStarted || isFinishing() || isDestroyed()) return;
        // Google's rule: no ad requests, and no ads SDK start-up, until consent allows it.
        if (consent == null || !consent.canRequestAds()) { Log.i(TAG, "ads off: no consent yet"); return; }
        adsStarted = true;
        MobileAds.initialize(this, status -> runOnUiThread(() -> {
            // Tells Google's ads SDK about the app's WebView, as AdMob asks of WebView apps.
            try { MobileAds.registerWebView(web); } catch (Throwable t) { Log.w(TAG, "registerWebView: " + t.getMessage()); }
            adHolder.post(this::loadBanner);
        }));
    }

    private void loadBanner() {
        if (isDestroyed()) return;
        dropBanner();
        int widthPx = webHolder.getWidth();
        if (widthPx == 0) { webHolder.postDelayed(this::loadBanner, 250); return; }
        int widthDp = (int) (widthPx / getResources().getDisplayMetrics().density);

        AdSize size = AdSize.getCurrentOrientationAnchoredAdaptiveBannerAdSize(this, widthDp);
        banner = new AdView(this);
        banner.setAdUnitId(BuildConfig.BANNER_ID);
        banner.setAdSize(size);
        banner.setAdListener(new AdListener() {
            @Override
            public void onAdLoaded() {
                Log.i(TAG, "banner loaded");
                adHolder.setVisibility(View.VISIBLE);
            }

            @Override
            public void onAdFailedToLoad(@NonNull LoadAdError e) {
                Log.w(TAG, "banner failed: " + e.getCode() + " " + e.getMessage());
                adHolder.setVisibility(View.GONE);   // no ad, no empty strip
            }
        });
        adHolder.addView(banner, new FrameLayout.LayoutParams(-1, size.getHeightInPixels(this), Gravity.CENTER));
        // Hold the space while the ad loads so nothing jumps under the person's finger.
        adHolder.setVisibility(View.VISIBLE);

        if (!consent.canRequestAds()) { dropBanner(); adHolder.setVisibility(View.GONE); return; }   // consent taken back
        banner.loadAd(new AdRequest.Builder().build());
    }

    private void dropBanner() {
        if (banner == null) return;
        adHolder.removeView(banner);
        banner.destroy();
        banner = null;
    }

    // ---------------------------------------------------------------- lifecycle

    @Override
    public void onConfigurationChanged(@NonNull Configuration c) {
        super.onConfigurationChanged(c);
        if (banner != null) adHolder.post(this::loadBanner);   // refit the banner to the new width
    }

    @Override
    protected void onSaveInstanceState(@NonNull Bundle out) {
        super.onSaveInstanceState(out);
        web.saveState(out);
    }

    @Override
    protected void onPause() {
        if (banner != null) banner.pause();
        web.onPause();
        super.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        web.onResume();
        if (banner != null) banner.resume();
    }

    @Override
    protected void onDestroy() {
        dropBanner();
        webHolder.removeAllViews();
        web.destroy();
        super.onDestroy();
    }
}
