const TARGET = "https://marco-cloud.onrender.com/health";

export default {
  async fetch(request) {
    const url = new URL(request.url);
    const now = new Date().toISOString();
    if (url.pathname === "/ping") {
      const started = Date.now();
      try {
        const r = await fetch(TARGET, { cf: { cacheTtl: 0 } });
        return Response.json({
          ok: r.ok,
          status: r.status,
          ms: Date.now() - started,
          at: now,
          target: TARGET,
        });
      } catch (e) {
        return Response.json({ ok: false, error: String(e), at: now, target: TARGET }, { status: 502 });
      }
    }
    if (url.pathname === "/api/info") {
      return Response.json({
        service: "marco-cloud-keepalive",
        purpose: "ping the Render free service every 10 minutes so it does not sleep",
        cron: "*/10 * * * *",
        target: TARGET,
        now_utc: now,
        platform: "Cloudflare Workers free plan (100,000 requests/day)",
      });
    }
    const html = `<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>منبّه سيرفر ماركو</title>
<style>
body{font-family:system-ui,Segoe UI,Tahoma,sans-serif;background:#0b1120;color:#e2e8f0;margin:0;padding:24px;line-height:1.9}
h1{font-size:1.35rem;color:#f6821f}
table{border-collapse:collapse;width:100%;max-width:640px;margin-top:14px}
td,th{border:1px solid #334155;padding:8px 12px;text-align:right;font-size:.95rem}
th{background:#1e293b;width:38%}
code{background:#1e293b;padding:2px 6px;border-radius:4px;direction:ltr;display:inline-block}
a{color:#7dd3fc}
</style></head><body>
<h1>منبّه سيرفر ماركو — شغال</h1>
<p>Worker صغير على Cloudflare بيبعت طلب لسيرفر Render كل ١٠ دقايق عشان يمنعه من النوم.</p>
<table>
<tr><th>الهدف</th><td><code>${TARGET}</code></td></tr>
<tr><th>الجدولة</th><td><code>*/10 * * * *</code></td></tr>
<tr><th>المنصة</th><td>Cloudflare Workers — مجاني بدون كارت</td></tr>
<tr><th>الوقت (UTC)</th><td><code>${now}</code></td></tr>
</table>
<p>اختبر بنفسك: <a href="/ping">/ping</a> · <a href="/api/info">/api/info</a></p>
</body></html>`;
    return new Response(html, { headers: { "content-type": "text/html; charset=utf-8" } });
  },

  async scheduled(event, env, ctx) {
    ctx.waitUntil(fetch(TARGET, { cf: { cacheTtl: 0 } }).catch(() => {}));
  },
};
