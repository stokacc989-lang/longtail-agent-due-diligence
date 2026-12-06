"""Render README screenshots from real generated reports (PIL, dark terminal theme)."""

import json
import textwrap

from PIL import Image, ImageDraw, ImageFont

from longtail.report import render_terminal

FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
]
BG = (13, 17, 23)
FG = (201, 209, 217)
ACCENT = (88, 166, 255)
GREEN = (63, 185, 80)
RED = (248, 81, 73)
YELLOW = (210, 153, 34)
MUTED = (139, 148, 158)


def font(size=15):
    for path in FONT_PATHS:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def render(lines, out, title, width=1180):
    f = font(15)
    line_h = 21
    pad = 22
    header_h = 34
    height = header_h + pad * 2 + line_h * len(lines)
    img = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width, header_h], fill=(22, 27, 34))
    for i, color in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([14 + i * 22, 11, 26 + i * 22, 23], fill=color)
    d.text((90, 9), title, font=font(13), fill=MUTED)
    y = header_h + pad
    for text, color in lines:
        d.text((pad, y), text, font=f, fill=color)
        y += line_h
    img.save(out)
    print(f"wrote {out} ({width}x{height})")


def colorize_terminal(text):
    lines = []
    for line in text.splitlines():
        if line.startswith("RISK SCORE"):
            color = YELLOW
        elif line.startswith("==="):
            color = ACCENT
        elif "CRITICAL" in line or "EXTREME" in line or "NEWBORN" in line or "ACTIVE" in line:
            color = RED
        elif "REVOKED" in line or "HEALTHY" in line or "CALM" in line or "DEEP" in line or "SEASONED" in line:
            color = GREEN
        elif "UNAVAILABLE" in line:
            color = MUTED
        else:
            color = FG
        lines.append((line, color))
    return lines


def main():
    fepe = json.load(open("examples/fepe-report.json"))
    term = render_terminal(fepe)
    lines = [("$ python -m longtail analyze 5pw5jABq…pump", MUTED), ("", FG)]
    lines += colorize_terminal(term)
    render(lines, "docs/demo-terminal.png", "longtail — analyze")

    md = open("examples/fepe-report.md").read().splitlines()
    memo = [("$ python -m longtail analyze 5pw5jABq…pump --format md", MUTED), ("", FG)]
    for line in md[:34]:
        wrapped = textwrap.wrap(line, 108) or [""]
        for w in wrapped:
            color = ACCENT if w.startswith("#") else (YELLOW if "Risk score" in w else FG)
            memo.append((w, color))
    render(memo, "docs/demo-memo.png", "longtail — due-diligence memo")

    ev_start = next(i for i, l in enumerate(md) if l.startswith("## Evidence"))
    ev = [("$ tail -25 fepe-report.md  # every figure cites its fetch", MUTED), ("", FG)]
    for line in md[ev_start:ev_start + 24]:
        wrapped = textwrap.wrap(line, 108) or [""]
        for w in wrapped:
            color = ACCENT if w.startswith("##") else (RED if "FAILED" in w else FG)
            ev.append((w, color))
    render(ev, "docs/demo-evidence.png", "longtail — evidence trail")


if __name__ == "__main__":
    main()
