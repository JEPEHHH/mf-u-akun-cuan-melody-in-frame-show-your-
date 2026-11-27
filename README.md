# Your Melody — SYMPHONY Prelude

Deterministic, offline renderer for the "Your Melody" section: eight notes on a
five-line staff plus the Prelude Pass number, presented as a tidy framed panel.

Run with Python 3, no packages to install:

    python3 main.py

It writes one 1024x1024 PNG to `/output/entry.png`. Set `MAKEFUN_OUTPUT_DIR`
to write somewhere else. If `/output` is not writable, it writes `entry.png`
next to the script. Everything is drawn from code — no fonts, images, network
calls, API keys or environment secrets are used.

The PNG is produced with `zlib` and `struct` from the standard library; the
5x7 bitmap glyphs and the pixel canvas are implemented in `main.py`.
