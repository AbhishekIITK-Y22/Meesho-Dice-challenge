from http.server import HTTPServer, SimpleHTTPRequestHandler
import json
import threading

HTML = """
<!doctype html>
<html>
  <head>
    <meta charset='utf-8' />
    <title>Smart COD Dashboard (Mock)</title>
    <style>
      body { font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; margin: 24px; }
      .kpi { display: inline-block; margin-right: 24px; padding: 12px 16px; border: 1px solid #ddd; border-radius: 8px; }
      .kpi h3 { margin: 0 0 8px 0; font-size: 14px; color: #555 }
      .kpi div { font-size: 20px; font-weight: 600; }
    </style>
  </head>
  <body>
    <h1>Smart COD Dashboard (Mock)</h1>
    <div class='kpi'><h3>COD RTO (pilot)</h3><div id='rto'>–</div></div>
    <div class='kpi'><h3>First Attempt Success</h3><div id='fas'>–</div></div>
    <div class='kpi'><h3>UPI PoD Conversion</h3><div id='pod'>–</div></div>
    <div class='kpi'><h3>WhatsApp Confirm CTR</h3><div id='wa'>–</div></div>
    <p>Polling live KPIs from API at 127.0.0.1:8000.</p>
    <script>
      async function poll(){
        try{
          const r = await fetch('http://127.0.0.1:8000/metrics/kpis');
          const k = await r.json();
          document.getElementById('rto').textContent = k.cod_rto_pilot + '%';
          document.getElementById('fas').textContent = k.first_attempt_success + '%';
          document.getElementById('pod').textContent = k.upi_pod_conversion + '%';
          document.getElementById('wa').textContent = k.whatsapp_confirm_ctr + '%';
        }catch(e){
          console.log(e);
        }
      }
      poll();
      setInterval(poll, 2000);
    </script>
  </body>
 </html>
"""


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(HTML.encode("utf-8"))
        else:
            super().do_GET()


def main():
    server = HTTPServer(("127.0.0.1", 8088), Handler)
    print("Dashboard running at http://127.0.0.1:8088")
    server.serve_forever()


if __name__ == "__main__":
    main()


