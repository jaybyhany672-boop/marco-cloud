import json, os, platform, time, socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

START = time.time()
REGION = os.environ.get("RENDER_REGION") or os.environ.get("REGION") or "unknown"
SERVICE = os.environ.get("RENDER_SERVICE_NAME") or "marco-cloud"


def info():
    return {
        "service": SERVICE,
        "host": socket.gethostname(),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "region": REGION,
        "uptime_seconds": round(time.time() - START, 1),
        "now_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "free_tier": "Render free web service (512 MB, 0.1 CPU, sleeps after 15 min idle)",
    }


PAGE = """<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>سيرفر ماركو السحابي</title>
<style>
body{{font-family:system-ui,Segoe UI,Tahoma,sans-serif;background:#0f172a;color:#e2e8f0;margin:0;padding:24px;line-height:1.9}}
h1{{font-size:1.5rem;color:#38bdf8}}
table{{border-collapse:collapse;width:100%;max-width:640px;margin-top:16px}}
td,th{{border:1px solid #334155;padding:8px 12px;text-align:right;font-size:.95rem}}
th{{background:#1e293b;width:40%}}
code{{background:#1e293b;padding:2px 6px;border-radius:4px;direction:ltr;display:inline-block}}
a{{color:#7dd3fc}}
</style></head><body>
<h1>سيرفر ماركو السحابي شغال</h1>
<p>خدمة حقيقية شغالة على طبقة مجانية بدون كارت. الصفحة دي بتتولد من السيرفر نفسه.</p>
<table>
<tr><th>الخدمة</th><td>{service}</td></tr>
<tr><th>المنصة</th><td>Render (Docker container)</td></tr>
<tr><th>المضيف</th><td><code>{host}</code></td></tr>
<tr><th>النظام</th><td><code>{platform}</code></td></tr>
<tr><th>بايثون</th><td>{python}</td></tr>
<tr><th>المنطقة</th><td>{region}</td></tr>
<tr><th>مدة التشغيل</th><td>{uptime} ثانية</td></tr>
<tr><th>الوقت (UTC)</th><td><code>{now}</code></td></tr>
</table>
<p>روابط: <a href="/health">/health</a> · <a href="/api/info">/api/info</a></p>
<p>ملاحظة: الخطة المجانية بتنام بعد ١٥ دقيقة بدون زيارات، وبتصحى لوحدها في أول زيارة (حوالي دقيقة).</p>
</body></html>"""


class H(BaseHTTPRequestHandler):
    server_version = "marco-cloud/1.0"

    def _send(self, code, body, ctype):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/health":
            return self._send(200, "ok", "text/plain; charset=utf-8")
        if path in ("/api/info", "/info"):
            return self._send(200, json.dumps(info(), ensure_ascii=False, indent=2), "application/json; charset=utf-8")
        i = info()
        page = PAGE.format(service=i["service"], host=i["host"], platform=i["platform"],
                           python=i["python"], region=i["region"],
                           uptime=i["uptime_seconds"], now=i["now_utc"])
        return self._send(200, page, "text/html; charset=utf-8")

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()
