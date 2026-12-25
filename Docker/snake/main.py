"""Start the Snake web server. Settings come from HOST and PORT."""
import os
import signal
import sys

from game.server import create_server


def main() -> None:
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))  # docker stop
    with create_server(host, port) as server:
        print(f"Snake is running. Open http://localhost:{port}")
        try:
            server.serve_forever()
        except KeyboardInterrupt:  # Ctrl+C
            pass
    print("Server stopped.")


if __name__ == "__main__":
    main()
