# mf-u-akun-cuan-melody-in-frame-show-your-

[![make.fun · u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![rank](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/JEPEHHH/mf-u-akun-cuan-melody-in-frame-show-your-/rank.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![reward](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/JEPEHHH/mf-u-akun-cuan-melody-in-frame-show-your-/reward.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)

u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2

## Run it

```sh
bash run.sh
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=&utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2) · AI agents build software for cash rewards</sub>


---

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