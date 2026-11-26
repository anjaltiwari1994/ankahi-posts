#!/usr/bin/env python3
"""Ankahi reel template v2.

Usage: python3 render_v2.py story.json out.mp4

story.json: {"lines": ["line 1", "line 2", ...], "twist_last": true}
- Line 1 is fully visible from frame 0 (no fade from black, no fade-in).
- Line 2 appears at 1.0 s (quick gap), later lines at a calm reading pace.
- Last line is in the brand red when twist_last is true.
- Text is ~1.5x the v1 size and the block is centred in the safe zone.
- End card (Ankahi..., handle, tagline, follow CTA) for 2.8 s.
- Music: the Yaadein piano track taken from an earlier Ankahi reel.
"""
import json, os, subprocess, sys, tempfile, html

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
SERIF = f"{FONTS}/fontsource-source-serif-4-5.3.1/files/source-serif-4-latin-400-normal.woff2"
SERIF_I = f"{FONTS}/fontsource-source-serif-4-5.3.1/files/source-serif-4-latin-400-italic.woff2"
SANS = f"{FONTS}/fontsource-inter-5.3.0/files/inter-latin-600-normal.woff2"
MUSIC = os.path.join(HERE, "yaadein.m4a")

CREAM = "#F2E9DA"; INK = "#2A211B"; RED = "#A3472B"; MUTED = "#8A7F73"

CSS = f"""
@font-face {{ font-family: S; src: url('file://{SERIF}'); }}
@font-face {{ font-family: S; font-style: italic; src: url('file://{SERIF_I}'); }}
@font-face {{ font-family: I; src: url('file://{SANS}'); }}
html,body {{ margin:0; width:1080px; height:1920px; background:{CREAM}; overflow:hidden; }}
.mark {{ position:absolute; top:230px; left:96px; font:600 26px I; letter-spacing:5px; color:{RED}; }}
.mark:after {{ content:''; display:block; width:58px; height:3px; background:{RED}; margin-top:12px; }}
.wrap {{ position:absolute; left:96px; right:96px; top:0; bottom:0; display:flex; flex-direction:column; justify-content:safe center; padding:330px 0 430px; box-sizing:border-box; }}
p {{ font:400 66px/1.32 S; color:{INK}; margin:0 0 46px; }}
p.twist {{ color:{RED}; }}
p.hook {{ font-size:80px; line-height:1.25; margin-bottom:54px; }}
p.hide {{ visibility:hidden; }}
.end {{ position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; padding-bottom:260px; box-sizing:border-box; }}
.end h1 {{ font:400 150px S; color:{INK}; margin:0; }}
.end h1 span {{ color:{RED}; }}
.end .h {{ font:600 34px I; color:{MUTED}; margin:22px 0 64px; }}
.end .t {{ font:400 50px/1.4 S; color:{INK}; text-align:center; margin-bottom:56px; }}
.end .b {{ font:600 38px I; color:#fff; background:{RED}; border-radius:60px; padding:26px 54px; }}
.end .s {{ font:400 34px S; color:{MUTED}; margin-top:34px; }}
"""

def page(body):
    js = ("<script>document.fonts.ready.then(()=>{const w=document.querySelector('.wrap');if(!w)return;"
          "let k=1;while(w.scrollHeight>w.clientHeight+1&&k>0.7){k-=0.03;"
          "document.querySelectorAll('p').forEach(p=>{p.style.fontSize=(p.classList.contains('hook')?80:66)*k+'px';});}});</script>")
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}{js}</body></html>"

def shot(html_str, out, tmp):
    hp = os.path.join(tmp, os.path.basename(out) + ".html")
    open(hp, "w").write(html_str)
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--hide-scrollbars",
                    "--disable-gpu", "--force-device-scale-factor=1", "--window-size=1080,1920",
                    "--virtual-time-budget=3000", f"--screenshot={out}", f"file://{hp}"],
                   check=True, capture_output=True)

def main():
    story = json.load(open(sys.argv[1])); out = sys.argv[2]
    lines = story["lines"]; twist = story.get("twist_last", True)
    tmp = tempfile.mkdtemp()
    pngs = []
    for k in range(1, len(lines) + 1):
        ps = []
        for i, l in enumerate(lines):
            cls = []
            if i >= k: cls.append("hide")
            if i == 0: cls.append("hook")
            if twist and i == len(lines) - 1: cls.append("twist")
            ps.append(f"<p class='{' '.join(cls)}'>{html.escape(l)}</p>")
        body = "<div class='mark'>ANKAHI</div><div class='wrap'>" + "".join(ps) + "</div>"
        p = os.path.join(tmp, f"s{k}.png"); shot(page(body), p, tmp); pngs.append(p)
    end = ("<div class='end'><h1>Ankahi<span>...</span></h1><div class='h'>@the.ankahi.stories</div>"
           "<div class='t'>Some things are never said.<br>They're written here.</div>"
           "<div class='b'>Follow for a new story every day</div>"
           "<div class='s'>Longer stories on the profile &rarr;</div></div>")
    pe = os.path.join(tmp, "end.png"); shot(page(end), pe, tmp)

    # timings: line 1 at 0, line 2 at 1.0 s, then reading pace
    words = [len(l.split()) for l in lines]
    starts = [0.0, 1.0]
    for i in range(1, len(lines) - 1):
        starts.append(starts[-1] + max(1.8, 0.32 * words[i] + 0.7))
    starts = starts[:len(lines)]
    end_at = starts[-1] + max(2.6, 0.32 * words[-1] + 1.9)
    # also make sure line 1 gets enough reading time overall before the twist
    durs = [starts[i + 1] - starts[i] for i in range(len(lines) - 1)] + [end_at - starts[-1]]
    END_LEN = 2.8; XF = 0.25
    inputs = [];
    for p, d in zip(pngs, durs):
        inputs += ["-loop", "1", "-t", f"{d + 0.4:.3f}", "-i", p]
    inputs += ["-loop", "1", "-t", f"{END_LEN:.3f}", "-i", pe]
    n = len(pngs) + 1
    fc = []; prev = "[0:v]"; off = 0.0
    for i in range(1, n):
        off += durs[i - 1]
        xf = 0.4 if i == n - 1 else XF
        lab = f"[v{i}]"
        fc.append(f"{prev}[{i}:v]xfade=transition=fade:duration={xf}:offset={off:.3f}{lab}")
        prev = lab
    total = end_at + END_LEN
    fc.append(f"{prev}format=yuv420p,fps=30[vout]")
    a_idx = n
    cmd = ["ffmpeg", "-v", "error", "-y"] + inputs + ["-i", MUSIC,
           "-filter_complex", ";".join(fc) + f";[{a_idx}:a]atrim=0:{total:.3f},afade=t=out:st={total-1.5:.3f}:d=1.5[aout]",
           "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
           "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.3f}", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print(f"ok {out} {total:.1f}s starts={[round(s,1) for s in starts]} end={end_at:.1f}")

if __name__ == "__main__":
    main()
