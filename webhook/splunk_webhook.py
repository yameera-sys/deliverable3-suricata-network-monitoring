from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from datetime import datetime, timezone
from pathlib import Path

LOG_FILE = Path.home() / "splunk_webhook_events.jsonl"

class WebhookHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        payload = self.rfile.read(length)

        try:
            data = json.loads(payload)
        except json.JSONDecodeError:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"Invalid JSON")
            return

        record = {
            "received_at": datetime.now(timezone.utc).isoformat(),
            "payload": data
        }

        with open(LOG_FILE, "a") as log:
            log.write(json.dumps(record) + "\n")

        print("\n[WEBHOOK RECEIVED]")
        print(json.dumps(data, indent=2))

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Webhook received successfully")

    def log_message(self, format, *args):
        print(format % args)

server = HTTPServer(("127.0.0.1", 5000), WebhookHandler)
print("Splunk webhook receiver listening on http://127.0.0.1:5000")
server.serve_forever()
