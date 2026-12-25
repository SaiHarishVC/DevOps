"""Tiny web server: the rules run in Python, the browser only draws."""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .logic import Direction, SnakeGame

PAGE = Path(__file__).with_name("index.html")
game = SnakeGame(24, 18)
lock = threading.Lock()


def state() -> dict:
    return {"columns": game.columns, "rows": game.rows, "snake": list(game.snake),
            "food": game.food, "score": game.score, "best": game.high_score,
            "over": game.game_over, "won": game.won}


class Handler(BaseHTTPRequestHandler):
    def reply(self, body: bytes, content_type: str) -> None:
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_state(self) -> None:
        self.reply(json.dumps(state()).encode(), "application/json")

    def do_GET(self) -> None:
        if self.path == "/":
            self.reply(PAGE.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/state":
            with lock:
                self.send_state()
        else:
            self.send_error(404)

    def do_POST(self) -> None:
        path, _, query = self.path.partition("?")
        with lock:
            if path == "/step":
                name = query.removeprefix("dir=").upper()
                if name in Direction.__members__:
                    game.turn(Direction[name])
                game.step()
            elif path == "/restart":
                game.reset()
            else:
                self.send_error(404)
                return
            self.send_state()

    def log_message(self, *args) -> None:
        pass  # the game sends many requests, so keep the logs quiet


def create_server(host: str, port: int) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), Handler)
