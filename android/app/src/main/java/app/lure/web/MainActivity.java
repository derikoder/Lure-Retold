package app.lure.web;

import android.app.Activity;
import android.net.Uri;
import android.util.Log;
import android.webkit.ConsoleMessage;
import android.webkit.WebResourceError;
import android.os.Bundle;
import android.view.View;
import android.view.WindowManager;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;

/** Lure of the Temptress: the browser game in a full-screen WebView. The game's files live in assets/web and are served to the page
 *  as https://appassets.lure.local/..., so fetch(), localStorage and audio behave as on a web server (byte ranges are supported for the music). */
public class MainActivity extends Activity {
    static final String HOST = "appassets.lure.local";
    private WebView web;

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        web = new WebView(this);
        setContentView(web);
        web.setBackgroundColor(0xFF000000);
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);                       // saves live in localStorage
        s.setMediaPlaybackRequiresUserGesture(false);       // sound and music may start from game code
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setUserAgentString(s.getUserAgentString() + " LureApp/0.1");     // the page knows it is inside the app (it is already fullscreen and landscape-locked)
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        WebView.setWebContentsDebuggingEnabled((getApplicationInfo().flags & android.content.pm.ApplicationInfo.FLAG_DEBUGGABLE) != 0);       // chrome://inspect over USB, in the test build only
        web.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) { return serve(r); }
            @Override public void onPageStarted(WebView v, String url, android.graphics.Bitmap f) { Log.d("LURE", "page started " + url); }
            @Override public void onPageFinished(WebView v, String url) { Log.d("LURE", "page finished " + url); }
            @Override public void onReceivedError(WebView v, WebResourceRequest r, WebResourceError e) { Log.e("LURE", "load error " + r.getUrl() + " code " + e.getErrorCode() + " " + e.getDescription()); }
        });
        web.setWebChromeClient(new WebChromeClient() {                       // the page's console output goes to logcat (tag LURE) for testing
            @Override public boolean onConsoleMessage(ConsoleMessage m) { Log.d("LURE", m.messageLevel() + ": " + m.message() + "  (" + m.sourceId() + ":" + m.lineNumber() + ")"); return true; }
        });
        if (state != null) web.restoreState(state); else web.loadUrl("https://" + HOST + "/index.html");
    }

    @Override protected void onSaveInstanceState(Bundle out) { super.onSaveInstanceState(out); web.saveState(out); }
    @Override protected void onPause() { super.onPause(); web.onPause(); web.pauseTimers(); }
    @Override protected void onResume() { super.onResume(); web.onResume(); web.resumeTimers(); }
    @Override protected void onDestroy() { if (web != null) { web.destroy(); web = null; } super.onDestroy(); }

    @Override public void onWindowFocusChanged(boolean focus) {
        super.onWindowFocusChanged(focus);
        if (focus) getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_FULLSCREEN
                | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN);
    }

    private static final Map<String, String> MIME = new HashMap<>();
    static {
        MIME.put("html", "text/html"); MIME.put("js", "text/javascript"); MIME.put("json", "application/json"); MIME.put("png", "image/png");
        MIME.put("ogg", "audio/ogg"); MIME.put("css", "text/css"); MIME.put("txt", "text/plain"); MIME.put("webmanifest", "application/manifest+json"); MIME.put("svg", "image/svg+xml");
    }

    private WebResourceResponse serve(WebResourceRequest r) {
        Uri u = r.getUrl();
        if (!HOST.equals(u.getHost())) return reply(404, "text/plain", new byte[0], null);          // the game never needs the network
        String path = u.getPath() == null || u.getPath().equals("/") ? "/index.html" : u.getPath();
        byte[] all;
        try (InputStream in = getAssets().open("web" + path)) {
            ByteArrayOutputStream bo = new ByteArrayOutputStream(Math.max(in.available(), 1024));
            byte[] buf = new byte[65536]; int n;
            while ((n = in.read(buf)) > 0) bo.write(buf, 0, n);
            all = bo.toByteArray();
        } catch (IOException e) { Log.w("LURE", "not found: " + path); return reply(404, "text/plain", new byte[0], null); }
        int dot = path.lastIndexOf('.');
        String ext = dot >= 0 ? path.substring(dot + 1).toLowerCase(Locale.ROOT) : "";
        String mime = MIME.containsKey(ext) ? MIME.get(ext) : "application/octet-stream";
        String range = r.getRequestHeaders() != null ? r.getRequestHeaders().get("Range") : null;
        if (range != null && range.startsWith("bytes=")) {                                         // audio asks for byte ranges (seeking, looping)
            try {
                String[] p = range.substring(6).split("-", -1);
                int from = p[0].isEmpty() ? Math.max(0, all.length - Integer.parseInt(p[1])) : Integer.parseInt(p[0]);
                int to = (p.length < 2 || p[1].isEmpty() || p[0].isEmpty()) ? all.length - 1 : Math.min(Integer.parseInt(p[1]), all.length - 1);
                if (from <= to && from < all.length) {
                    byte[] part = new byte[to - from + 1]; System.arraycopy(all, from, part, 0, part.length);
                    Map<String, String> h = new HashMap<>(); h.put("Content-Range", "bytes " + from + "-" + to + "/" + all.length);
                    return reply(206, mime, part, h);
                }
            } catch (NumberFormatException ignored) { }
        }
        return reply(200, mime, all, null);
    }

    private static WebResourceResponse reply(int code, String mime, byte[] body, Map<String, String> extra) {
        Map<String, String> h = new HashMap<>();
        h.put("Access-Control-Allow-Origin", "*"); h.put("Accept-Ranges", "bytes"); h.put("Cache-Control", "no-cache"); h.put("Content-Length", String.valueOf(body.length));
        if (extra != null) h.putAll(extra);
        String reason = code == 200 ? "OK" : code == 206 ? "Partial Content" : "Not Found";
        WebResourceResponse res = new WebResourceResponse(mime, mime.startsWith("text/") || mime.contains("json") || mime.contains("javascript") ? "utf-8" : null, code, reason, h, new ByteArrayInputStream(body));
        return res;
    }
}
