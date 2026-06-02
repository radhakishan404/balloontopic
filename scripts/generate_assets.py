#!/usr/bin/env python3
"""Generate README screenshots and social preview for BalloonTopic."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        "/System/Library/Fonts/SFNSMono.ttf",
        "/System/Library/Fonts/Menlo.ttc",
        "/Library/Fonts/SF-Mono-Regular.otf",
        "/System/Library/Fonts/Supplemental/Andale Mono.ttf",
    ]
    bold_candidates = [
        "/System/Library/Fonts/SFNSMono.ttf",
        "/System/Library/Fonts/Menlo.ttc",
    ]
    for path in (bold_candidates if bold else candidates):
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def draw_rounded_rect(draw, xy, radius, fill):
    x0, y0, x1, y1 = xy
    draw.rounded_rectangle(xy, radius=radius, fill=fill)


def terminal_window(title: str, lines: list[str], prompt: str = "$") -> Image.Image:
    pad = 24
    line_h = 22
    width = 920
    height = pad * 2 + 36 + len(lines) * line_h + 8
    img = Image.new("RGB", (width, height), "#0d1117")
    draw = ImageDraw.Draw(img)

    draw_rounded_rect(draw, (0, 0, width - 1, height - 1), 14, "#161b22")
    draw_rounded_rect(draw, (1, 1, width - 2, height - 2), 13, "#0d1117")

    title_font = load_font(13)
    mono = load_font(14)
    mono_bold = load_font(14, bold=True)

    for i, color in enumerate(["#ff5f57", "#febc2e", "#28c840"], start=pad):
        draw.ellipse((i, pad, i + 12, pad + 12), fill=color)
    draw.text((pad + 52, pad - 2), title, fill="#8b949e", font=title_font)

    y = pad + 36
    for line in lines:
        if line.startswith("$ "):
            draw.text((pad, y), prompt, fill="#58a6ff", font=mono_bold)
            draw.text((pad + 18, y), line[2:], fill="#e6edf3", font=mono)
        elif line.startswith("  "):
            draw.text((pad, y), line, fill="#7ee787", font=mono)
        elif line.startswith("→ "):
            draw.text((pad, y), line, fill="#ffa657", font=mono)
        elif line.startswith("==="):
            draw.text((pad, y), line, fill="#d2a8ff", font=mono_bold)
        elif "|" in line and "ID" in line:
            draw.text((pad, y), line, fill="#79c0ff", font=mono)
        elif line.startswith("---") or line.startswith("----"):
            draw.text((pad, y), line, fill="#484f58", font=mono)
        elif "<-- current" in line:
            draw.text((pad, y), line, fill="#ffa657", font=mono)
        else:
            draw.text((pad, y), line, fill="#c9d1d9", font=mono)
        y += line_h
    return img


def chat_window(title: str, messages: list[tuple[str, str]]) -> Image.Image:
    pad = 24
    width = 920
    line_h = 20
    total_lines = sum(max(1, len(m[1].split("\n"))) + 1 for m in messages)
    height = pad * 2 + 36 + total_lines * line_h + len(messages) * 8
    img = Image.new("RGB", (width, height), "#1e1e1e")
    draw = ImageDraw.Draw(img)
    draw_rounded_rect(draw, (0, 0, width - 1, height - 1), 14, "#252526")

    title_font = load_font(13)
    body = load_font(14)
    label = load_font(13, bold=True)

    for i, color in enumerate(["#ff5f57", "#febc2e", "#28c840"], start=pad):
        draw.ellipse((i, pad, i + 12, pad + 12), fill=color)
    draw.text((pad + 52, pad - 2), title, fill="#cccccc", font=title_font)

    y = pad + 40
    for role, text in messages:
        color = "#4fc1ff" if role == "You" else "#c586c0"
        draw.text((pad, y), role, fill=color, font=label)
        y += line_h
        for line in text.split("\n"):
            fill = "#d4d4d4" if role == "You" else "#cccccc"
            draw.text((pad + 8, y), line, fill=fill, font=body)
            y += line_h
        y += 8
    return img


def social_preview() -> Image.Image:
    w, h = 1280, 640
    img = Image.new("RGB", (w, h), "#0d1117")
    draw = ImageDraw.Draw(img)

    for y in range(h):
        t = y / h
        r = int(13 + (30 - 13) * t)
        g = int(17 + (60 - 17) * t)
        b = int(23 + (100 - 23) * t)
        draw.line([(0, y), (w, y)], fill=(r, g, b))

    accent = "#58a6ff"
    draw.ellipse((980, -80, 1380, 320), fill="#1f6feb33")
    draw.ellipse((-120, 420, 380, 820), fill="#23863633")

    title = load_font(72, bold=True)
    subtitle = load_font(28)
    tag = load_font(22)

    draw.text((80, 180), "BalloonTopic", fill="#ffffff", font=title)
    draw.text(
        (84, 280),
        "Persistent context for multi-feature AI development",
        fill="#c9d1d9",
        font=subtitle,
    )
    draw.text((84, 360), "Cursor  ·  Claude Code  ·  Codex", fill=accent, font=tag)
    draw.text((84, 420), "Never re-explain your feature to the agent again", fill="#8b949e", font=tag)

    balloon = load_font(120, bold=True)
    draw.text((1040, 460), "🎈", fill="#ffffff", font=balloon)

    draw.rounded_rectangle((80, 500, 430, 548), radius=24, outline=accent, width=2)
    draw.text((108, 512), "/bt create  ·  switch  ·  done", fill=accent, font=tag)
    draw.text((980, 580), "radhakishan404/balloontopic", fill="#484f58", font=tag)
    return img


def main():
    ASSETS.mkdir(exist_ok=True)

    list_file = ASSETS / "demo-list.txt"
    list_lines = (
        list_file.read_text().strip().splitlines()
        if list_file.exists()
        else [
            "ID                   | Branch                    | Status     | Last Active          | ",
            "---------------------+---------------------------+------------+----------------------+-",
            "cart-bug             | fix/cart-total            | active     | 2026-06-02T10:32:52Z | ",
            "dashboard-v2         | feature/dashboard-v2      | active     | 2026-06-02T10:32:52Z | ",
            "user-auth            | feature/user-auth         | active     | 2026-06-02T10:32:52Z |  <-- current",
        ]
    )
    list_img = terminal_window(
        "balloontopic — bt.sh list",
        ["$ bash scripts/bt.sh list", ""] + list_lines,
    )
    list_img.save(ASSETS / "demo-list.png")

    show_file = ASSETS / "demo-show.txt"
    show_lines = (
        show_file.read_text().strip().splitlines()
        if show_file.exists()
        else [
            "=== User Authentication ===",
            "ID:          user-auth",
            "Branch:      feature/user-auth",
            "Base:        main",
            "Status:      active",
            "Description: Implement JWT auth with login, signup, refresh tokens",
        ]
    )
    show_img = terminal_window(
        "balloontopic — bt.sh show user-auth",
        ["$ bash scripts/bt.sh show user-auth", ""] + show_lines,
    )
    show_img.save(ASSETS / "demo-show.png")

    switch_img = chat_window(
        "Cursor — Agent chat after /bt switch user-auth",
        [
            (
                "You",
                "/bt switch user-auth",
            ),
            (
                "Agent",
                "Welcome back to User Authentication (feature/user-auth).\n\n"
                "Done: login endpoint, JWT middleware, signup form.\n"
                "TODO: refresh tokens, auth tests, password reset.\n"
                "Key files: services/auth-service/.../login.ts,\n"
                "           awm_frontend/.../Login.tsx\n"
                "Deploy: auth-service first, set AUTH_JWT_SECRET in staging.",
            ),
        ],
    )
    switch_img.save(ASSETS / "demo-switch.png")

    social_preview().save(ASSETS / "social-preview.png")
    print("Generated assets in", ASSETS)


if __name__ == "__main__":
    main()
