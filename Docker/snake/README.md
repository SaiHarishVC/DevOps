# Snake in the browser

A Python Snake game served at http://localhost:8000, in a distroless container.

## Run it

    docker build -t snake-game .
    docker run --rm -p 127.0.0.1:8000:8000 snake-game

Open http://localhost:8000. Press Space to start, arrows or WASD to move, R to restart.
Press Ctrl+C in the terminal to stop.

## Commands explained

| Command part | What it does and why |
|---|---|
| `docker build` | Creates the image from the Dockerfile. |
| `-t snake-game` | Names the image. |
| `.` | Uses the current folder as the source. |
| `docker run` | Starts a container from the image. |
| `--rm` | Deletes the container when it stops. |
| `-p 127.0.0.1:8000:8000` | Connects port 8000 on your computer to port 8000 in the container. Only your computer can reach it. |
| `docker images snake-game` | Shows the image size. |

If port 8000 is busy, use `-p 127.0.0.1:9000:8000` and open http://localhost:9000.

## Files

| File | What it does |
|---|---|
| `main.py` | Starts the server and stops it cleanly. |
| `game/logic.py` | Game rules, score and restart. |
| `game/server.py` | Serves the page and handles moves. |
| `game/index.html` | Draws the board and reads the keyboard. |
| `game/__init__.py` | Makes `game` a Python package. |
| `tests/test_logic.py` | Checks the rules. |
| `tests/test_server.py` | Checks the web server. |
| `requirements.txt` | Empty apart from a note: no packages are needed. |
| `Dockerfile` | Builds the image in two stages. |
| `.dockerignore` | Keeps caches, venvs and `.git` out of the build. |

## Dockerfile explained

| Line | Why |
|---|---|
| `FROM ... AS builder` | A temporary stage with a full Python image. |
| `RUN python -m unittest` | Tests the game during the build, with no display needed. |
| `FROM gcr.io/distroless/...:nonroot` | Small final image: no shell or package manager, not root. |
| `COPY --from=builder` | Takes only the game, not the tests. |
| `ENV` | No `.pyc` files, instant logs, and accept connections from outside the container. |
| `EXPOSE 8000` | Documents the port. `-p` is what actually publishes it. |
| `ENTRYPOINT` | Starts the server. |

## Good to know

There is one shared game, so play in one browser tab at a time. The best score resets
when the container stops.

## Run without Docker (Python 3.10 or newer)

    python main.py
    python -m unittest discover -s tests
