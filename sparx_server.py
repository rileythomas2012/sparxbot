#!/usr/bin/env python3
"""Local Gemini service for the Sparxbot Chrome extension."""

import argparse
import base64
import binascii
import json
import os
import re
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

from google.genai.errors import APIError

from sparx_tutor import get_answer


HOST = "127.0.0.1"
PORT = 8765
MAX_REQUEST_BYTES = 12 * 1024 * 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXTENSION_ID_PATTERN = re.compile(r"[a-p]{32}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the local Gemini service.")
    parser.add_argument(
        "--extension-id",
        required=True,
        help="Chrome extension ID shown on chrome://extensions",
    )
    args = parser.parse_args()
    if not EXTENSION_ID_PATTERN.fullmatch(args.extension_id):
        parser.error("extension ID must be exactly 32 characters from a through p")
    return args


class RequestHandler(BaseHTTPRequestHandler):
    extension_origin = ""

    def _send_json(self, status: int, payload: dict, allow_origin: bool = False) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        if allow_origin:
            self.send_header("Access-Control-Allow-Origin", self.extension_origin)
            self.send_header("Vary", "Origin")
        self.end_headers()
        self.wfile.write(body)

    def _has_allowed_origin(self) -> bool:
        return self.headers.get("Origin") == self.extension_origin

    def do_OPTIONS(self) -> None:
        if self.path != "/answer" or not self._has_allowed_origin():
            self.send_error(403)
            return

        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", self.extension_origin)
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Max-Age", "300")
        self.send_header("Vary", "Origin")
        self.end_headers()

    def do_POST(self) -> None:
        if self.path != "/answer":
            self._send_json(404, {"error": "Not found."})
            return
        if not self._has_allowed_origin():
            self._send_json(403, {"error": "Request origin is not allowed."})
            return
        if self.headers.get_content_type() != "application/json":
            self._send_json(415, {"error": "Expected an application/json request."}, True)
            return

        try:
            content_length = int(self.headers.get("Content-Length", ""))
        except ValueError:
            self._send_json(411, {"error": "A valid Content-Length header is required."}, True)
            return
        if content_length < 1:
            self._send_json(400, {"error": "Request body is empty."}, True)
            return
        if content_length > MAX_REQUEST_BYTES:
            self._send_json(413, {"error": "Screenshot is too large."}, True)
            return

        try:
            request_data = json.loads(self.rfile.read(content_length))
            image_data = request_data["image"]
            if not isinstance(image_data, str) or not image_data.startswith(
                "data:image/png;base64,"
            ):
                raise ValueError("Expected a PNG screenshot.")
            image_bytes = base64.b64decode(image_data.partition(",")[2], validate=True)
        except (KeyError, TypeError, ValueError, UnicodeDecodeError, binascii.Error):
            self._send_json(400, {"error": "Invalid PNG screenshot request."}, True)
            return

        if not image_bytes.startswith(PNG_SIGNATURE):
            self._send_json(400, {"error": "Screenshot data is not a valid PNG."}, True)
            return

        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            self._send_json(503, {"error": "GEMINI_API_KEY is not configured on the server."}, True)
            return

        try:
            answer = get_answer(image_bytes, "image/png", api_key)
        except APIError as error:
            print(f"Gemini API request failed: {error}", file=sys.stderr)
            self._send_json(502, {"error": "Gemini request failed; check the server output."}, True)
            return
        except RuntimeError as error:
            print(str(error), file=sys.stderr)
            self._send_json(502, {"error": "Gemini returned no answer."}, True)
            return

        self._send_json(200, {"answer": answer}, True)

    def log_message(self, format: str, *args: object) -> None:
        print(f"{self.address_string()} - {format % args}", file=sys.stderr)


def main() -> None:
    args = parse_args()
    if not os.environ.get("GEMINI_API_KEY"):
        print("Set GEMINI_API_KEY before starting the server.", file=sys.stderr)
        raise SystemExit(2)

    RequestHandler.extension_origin = f"chrome-extension://{args.extension_id}"
    server = HTTPServer((HOST, PORT), RequestHandler)
    print(f"Gemini service listening at http://{HOST}:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Gemini service.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
