"""Server-side Daily Shloka + Rotating Heritage Background PNG Card Renderer.

Generates lightweight 1080x1080 WhatsApp-ready cards compositing today's verified
Sanskrit shloka + localized meaning over one of the 4 bespoke Gita/Upanishad paintings.
"""

from datetime import date
import io
from pathlib import Path
from typing import Any, Dict, List

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
HERO_ASSETS = [
    ROOT_DIR / "frontend" / "assets" / "hero-1-kurukshetra.webp",
    ROOT_DIR / "frontend" / "assets" / "hero-2-ganga.webp",
    ROOT_DIR / "frontend" / "assets" / "hero-3-diya.webp",
    ROOT_DIR / "frontend" / "assets" / "hero-4-banyan.webp",
]
FONT_SERIF = ROOT_DIR / "app" / "assets" / "fonts" / "FreeSerif.ttf"
FONT_BOLD = ROOT_DIR / "app" / "assets" / "fonts" / "FreeSansBold.ttf"

KICKER_LABELS = {
    "en": "UPNISHAD.AI  •  SHLOKA OF THE DAY",
    "hi": "UPNISHAD.AI  •  आज का श्लोक",
    "mr": "UPNISHAD.AI  •  आजचा श्लोक",
    "gu": "UPNISHAD.AI  •  આજનો શ્લોક",
}

FOOTER_LABELS = {
    "en": "upnishad.ai  •  Tap message link to explore",
    "hi": "upnishad.ai  •  विस्तार से पढ़ने के लिए लिंक खोलें",
    "mr": "upnishad.ai  •  सविस्तर वाचण्यासाठी लिंक उघडा",
    "gu": "upnishad.ai  •  વિગતવાર વાંચવા લિંક ખોલો",
}


def _load_font(path: Path, size: int):
    from PIL import ImageFont

    if path.exists():
        return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def _wrap_text(draw, text: str, font, max_width: int) -> List[str]:
    lines: List[str] = []
    for paragraph in (text or "").splitlines():
        words = paragraph.split()
        if not words:
            continue
        current = ""
        for word in words:
            candidate = f"{current} {word}".strip()
            bbox = draw.textbbox((0, 0), candidate, font=font)
            if (bbox[2] - bbox[0]) > max_width and current:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
    return lines


def render_daily_shloka_card(verse: Dict[str, Any], lang: str = "en", day_ordinal: int | None = None) -> bytes:
    """Renders a 1080x1080 PNG card with today's shloka over rotating Gita/Upanishad art."""
    from PIL import Image, ImageDraw

    size = 1080
    ordinal = day_ordinal if day_ordinal is not None else date.today().toordinal()
    available_bg = [p for p in HERO_ASSETS if p.exists()]

    if available_bg:
        bg_path = available_bg[ordinal % len(available_bg)]
        raw_bg = Image.open(bg_path).convert("RGBA")
        # Center-crop to square before resizing to 1080x1080
        w, h = raw_bg.size
        side = min(w, h)
        left = (w - side) // 2
        top = (h - side) // 2
        canvas = raw_bg.crop((left, top, left + side, top + side)).resize(
            (size, size), Image.Resampling.LANCZOS
        )
    else:
        canvas = Image.new("RGBA", (size, size), (28, 21, 16, 255))

    # Warm dark atmospheric scrim for crisp WCAG AA+ readability
    overlay = Image.new("RGBA", (size, size), (20, 14, 10, 178))
    canvas = Image.alpha_composite(canvas, overlay)
    draw = ImageDraw.Draw(canvas)

    # Subtle heritage double frame
    draw.rectangle([44, 44, size - 44, size - 44], outline=(232, 169, 98, 210), width=3)
    draw.rectangle([58, 58, size - 58, size - 58], outline=(232, 169, 98, 90), width=1)

    f_kicker = _load_font(FONT_BOLD, 26)
    f_ref = _load_font(FONT_SERIF, 34)
    f_sanskrit = _load_font(FONT_SERIF, 42)
    f_footer = _load_font(FONT_SERIF, 24)

    kicker = KICKER_LABELS.get(lang, KICKER_LABELS["en"])
    draw.text((92, 98), kicker, font=f_kicker, fill=(246, 186, 112, 255))
    draw.text((92, 154), str(verse.get("ref_display") or verse.get("id") or ""), font=f_ref, fill=(255, 244, 226, 230))
    draw.line([(92, 210), (340, 210)], fill=(232, 169, 98, 170), width=2)

    # Verified Sanskrit Shloka
    y = 248
    sanskrit_lines = _wrap_text(draw, str(verse.get("sanskrit") or ""), f_sanskrit, 896)[:5]
    for line in sanskrit_lines:
        draw.text((92, y), line, font=f_sanskrit, fill=(255, 250, 242, 255))
        y += 58

    # Subtle accent divider
    y += 22
    draw.line([(92, y), (220, y)], fill=(232, 169, 98, 150), width=2)
    y += 32

    # Localized plain meaning (auto-shrink font to avoid clipping)
    meaning_text = str(verse.get("meaning") or verse.get(lang) or verse.get("en") or "")
    meaning_size = 34
    meaning_lines: List[str] = []
    f_meaning = _load_font(FONT_SERIF, meaning_size)
    while meaning_size >= 22:
        f_meaning = _load_font(FONT_SERIF, meaning_size)
        meaning_lines = _wrap_text(draw, meaning_text, f_meaning, 896)
        if y + len(meaning_lines) * (meaning_size + 14) <= 920:
            break
        meaning_size -= 2

    for line in meaning_lines[:10]:
        draw.text((92, y), line, font=f_meaning, fill=(242, 236, 226, 245))
        y += meaning_size + 14

    # Footer bar
    footer = FOOTER_LABELS.get(lang, FOOTER_LABELS["en"])
    draw.text((92, size - 108), footer, font=f_footer, fill=(246, 186, 112, 235))

    buf = io.BytesIO()
    canvas.convert("RGB").save(buf, format="PNG", optimize=True)
    return buf.getvalue()
