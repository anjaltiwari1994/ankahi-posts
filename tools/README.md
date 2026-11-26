# Ankahi reel renderer (template v2)

    python3 tools/render_v2.py tools/stories/<name>.json <out>.mp4

story.json: {"lines": [hook, line2, ..., twist], "twist_last": true}

- Needs google-chrome (headless) and ffmpeg.
- Line 1 = hook, shown full and large from frame 0. Line 2 at 1.0 s, then reading pace. Last line in brand red. End card 2.8 s.
- Text auto-shrinks if a story is too long; keep stories to 3-5 lines, each under ~15 words.
- Music: tools/yaadein.m4a (original Yaadein soft piano), fonts in tools/fonts.
- Use curly apostrophes and quotes (’ “ ”) in story text.
- Output goes to 2026-11/reels-v2/ (or a YYYY-MM/reels-v2/ folder for later months); main reels v2-*, trial reels t*-*.
