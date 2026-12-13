"""진짜 anthropic SDK 를 '가짜 서버' 에 연결해서 테스트하기 위한 작은 HTTP 서버.

API 키 없이도 SDK 호출 코드(요청 모양 · 응답 해석)가 맞는지 확인할 수 있어요.
"""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer


class StubAnthropic:
    def __init__(self, replies: list[dict]):
        self.replies = list(replies)  # 차례대로 돌려줄 응답들
        self.requests: list[dict] = []  # 받은 요청 본문 기록
        stub = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                stub.requests.append(
                    {
                        "path": self.path,
                        "body": body,
                        "headers": {k.lower(): v for k, v in self.headers.items()},
                    }
                )
                reply = stub.replies.pop(0)
                data = json.dumps(reply).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *args):
                pass

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()


def message(content: list[dict], stop_reason: str = "end_turn") -> dict:
    return {
        "id": "msg_stub",
        "type": "message",
        "role": "assistant",
        "model": "claude-opus-5-5",
        "content": content,
        "stop_reason": stop_reason,
        "stop_sequence": None,
        "usage": {"input_tokens": 10, "output_tokens": 5},
    }


def text(t: str) -> dict:
    return {"type": "text", "text": t}


def tool_use(id_: str, name: str, args: dict) -> dict:
    return {"type": "tool_use", "id": id_, "name": name, "input": args}
