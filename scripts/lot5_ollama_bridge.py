"""Adapt the model-free scripts.history request to a pinned local Ollama model."""

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


MODEL = "qwen2.5:1.5b"
DIGEST = "65ec06548149b04c096a120e4a6da9d4017ea809c91734ea5631e89f96ddc57b"
OLLAMA = "http://127.0.0.1:11434"


def verify_model():
    with urlopen(f"{OLLAMA}/api/tags", timeout=10) as response:
        models = json.load(response)["models"]
    if not any(m["name"] == MODEL and m["digest"] == DIGEST for m in models):
        raise SystemExit(f"Required local model {MODEL} with digest {DIGEST} is missing")


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/v1/chat/completions":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 1 or length > 1_000_000:
                self.send_error(413)
                return
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload.get("messages"), list):
                self.send_error(400, "messages list required")
                return
            payload["model"] = MODEL
            payload["stream"] = False
            request = Request(
                f"{OLLAMA}/v1/chat/completions",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            with urlopen(request, timeout=180) as response:
                result = response.read()
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(result)))
            self.end_headers()
            self.wfile.write(result)
        except (HTTPError, URLError, ValueError, KeyError) as exc:
            self.send_error(502, str(exc))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    verify_model()
    print(f"Lot 5 bridge: 127.0.0.1:{args.port} -> Ollama {MODEL} ({DIGEST})", flush=True)
    ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()
