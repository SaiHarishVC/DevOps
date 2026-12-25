import json
import threading
import unittest
from urllib.request import Request, urlopen

from game.server import create_server


class ServerTests(unittest.TestCase):
    def test_page_step_and_restart(self):
        server = create_server("127.0.0.1", 0)  # 0 picks any free port
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_port}"
            self.assertIn(b"<canvas", urlopen(url + "/", timeout=5).read())
            for path in ("/step?dir=up", "/restart"):
                reply = urlopen(Request(url + path, method="POST"), timeout=5)
                self.assertEqual(json.load(reply)["score"] % 10, 0)
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == "__main__":
    unittest.main()
