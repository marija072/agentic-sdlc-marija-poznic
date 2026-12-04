FROM python:3.12-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends libtk8.6 \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 1000 minesweeper \
    && useradd --uid 1000 --gid 1000 --create-home --shell /usr/sbin/nologin minesweeper

WORKDIR /app

COPY src/__init__.py src/__main__.py src/board.py src/game.py src/ui.py ./src/

USER minesweeper
CMD ["python", "-m", "src"]
