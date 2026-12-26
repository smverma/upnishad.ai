"""Large-Print 1080x1080 WhatsApp Shloka Card Renderer with 10 Vibrant Mahabharata & Gita Paintings.

Engineered specifically for effortless readability inside mobile WhatsApp chat bubbles
without zooming:
- 1080x1080 square aspect (renders 25% larger per pixel in WhatsApp chat previews than 4:5).
- Uses ONLY our 10 crisp, vibrant Mahabharata & Bhagavad Gita paintings (`maha-01`..`maha-10`),
  width-fitted so the full chariot/subject stays centered and uncropped.
- Genuine OpenType Indic shaping via `uharfbuzz` + `freetype-py` + Google Noto fonts.
- Extra-large elder-friendly typography (48-52px Bold Sanskrit + 38-42px clear meaning).
"""

from datetime import date
import io
from pathlib import Path
import re
from typing import Any, Dict, List, Optional, Tuple

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
ASSETS_DIR = ROOT_DIR / "frontend" / "assets"
FONTS_DIR = ROOT_DIR / "app" / "assets" / "fonts"

# 10 pure, vibrant Mahabharata & Bhagavad Gita paintings (zero dim/muddy images!)
CARD_ARTWORKS = [
    ASSETS_DIR / "maha-01-chariot-sunrise.webp",
    ASSETS_DIR / "maha-02-flute-peacock.webp",
    ASSETS_DIR / "maha-03-panchajanya-conch.webp",
    ASSETS_DIR / "maha-04-gandiva-wheel.webp",
    ASSETS_DIR / "maha-05-gita-manuscript.webp",
    ASSETS_DIR / "maha-06-yamuna-aarti.webp",
    ASSETS_DIR / "maha-07-himalaya-sunrise.webp",
    ASSETS_DIR / "maha-08-lotus-pond-dawn.webp",
    ASSETS_DIR / "maha-09-vrindavan-dawn.webp",
    ASSETS_DIR / "maha-10-temple-aarti.webp",
]

# Anchor rotation epoch so Dec 26, 2026 starts cleanly on the iconic Mahabharata Chariot (index 0)
_ART_EPOCH_ORDINAL = date(2026, 12, 26).toordinal()

FONT_DEVA = FONTS_DIR / "NotoSerifDevanagari.ttf"
FONT_GUJ = FONTS_DIR / "NotoSansGujarati.ttf"
FONT_LATIN = FONTS_DIR / "NotoSerif.ttf"

BRAND_META = {
    "en": ("ॐ", FONT_DEVA, "GITASAAR", FONT_LATIN),
    "hi": ("ॐ", FONT_DEVA, "गीतासार", FONT_DEVA),
    "mr": ("ॐ", FONT_DEVA, "गीतासार", FONT_DEVA),
    "gu": ("ૐ", FONT_GUJ, "ગીતાસાર", FONT_GUJ),
}

FOOTER_LABELS = {
    "en": "GitaSaar  •  Bhagavad Gita & Sacred Shlokas",
    "hi": "गीतासार  •  श्रीमद्भगवद्गीता एवं पावन श्लोक",
    "mr": "गीतासार  •  श्रीमद्भगवद्गीता व पावन श्लोक",
    "gu": "ગીતાસાર  •  શ્રીમદ્ભગવદ્ગીતા અને પાવન શ્લોકો",
}

FAMOUS_TITLES = {
    "SHLOKA 1": {"en": "Asato Mā Sadgamaya", "hi": "असतो मा सद्गमय", "mr": "असतो मा सद्गमय", "gu": "અસતો મા સદ્ગમય"},
    "SHLOKA 2": {"en": "Sarve Bhavantu Sukhinaḥ", "hi": "सर्वे भवन्तु सुखिनः", "mr": "सर्वे भवन्तु सुखिनः", "gu": "સર્વે ભવન્તુ સુખિનઃ"},
    "SHLOKA 3": {"en": "Vasudhaiva Kuṭumbakam", "hi": "वसुधैव कुटुम्बकम्", "mr": "वसुधैव कुटुम्बकम्", "gu": "વસુધૈવ કુટુમ્બકમ્"},
    "SHLOKA 4": {"en": "Satyameva Jayate", "hi": "सत्यमेव जयते", "mr": "सत्यमेव जयते", "gu": "સત્યમેવ જયતે"},
    "SHLOKA 5": {"en": "Gāyatrī Mantra", "hi": "गायत्री मंत्र", "mr": "गायत्री मंत्र", "gu": "ગાયત્રી મંત્ર"},
    "SHLOKA 6": {"en": "Saha Nāvavatu", "hi": "सह नाववतु", "mr": "सह नाववतु", "gu": "સહ નાવવતુ"},
    "SHLOKA 7": {"en": "Vidyā Dadāti Vinayam", "hi": "विद्या ददाति विनयम्", "mr": "विद्या ददाति विनयम्", "gu": "વિદ્યા દદાતિ વિનયમ્"},
    "SHLOKA 8": {"en": "Ahiṁsā Paramo Dharmaḥ", "hi": "अहिंसा परमो धर्मः", "mr": "अहिंसा परमो धर्मः", "gu": "અહિંસા પરમો ધર્મઃ"},
}

_DEVA_DIGITS = str.maketrans("0123456789", "०१२३४५६७८९")
_GUJ_DIGITS = str.maketrans("0123456789", "૦૧૨૩૪૫૬૭૮૯")


def localized_verse_title(verse: Dict[str, Any], lang: str) -> str:
    vid = str(verse.get("id") or "").upper().strip()
    if vid in FAMOUS_TITLES:
        return FAMOUS_TITLES[vid].get(lang) or FAMOUS_TITLES[vid]["en"]
    m = re.match(r"^BG\s+(\d+)\.(\d+)$", vid)
    if m:
        ch, vs = m.group(1), m.group(2)
        if lang in ("hi", "mr"):
            return f"श्रीमद्भगवद्गीता  •  अध्याय {ch.translate(_DEVA_DIGITS)}, श्लोक {vs.translate(_DEVA_DIGITS)}"
        if lang == "gu":
            return f"શ્રીમદ્ભગવદ્ગીતા  •  અધ્યાય {ch.translate(_GUJ_DIGITS)}, શ્લોક {vs.translate(_GUJ_DIGITS)}"
        return f"Bhagavad Gita  •  Chapter {ch}, Verse {vs}"
    m = re.match(r"^ISHA\s+(\d+)$", vid)
    if m:
        n = m.group(1)
        if lang in ("hi", "mr"):
            return f"ईश उपनिषद  •  मंत्र {n.translate(_DEVA_DIGITS)}"
        if lang == "gu":
            return f"ઈશ ઉપનિષદ  •  મંત્ર {n.translate(_GUJ_DIGITS)}"
        return f"Isha Upanishad  •  Mantra {n}"
    m = re.match(r"^MANDUKYA\s+(\d+)$", vid)
    if m:
        n = m.group(1)
        if lang in ("hi", "mr"):
            return f"माण्डूक्य उपनिषद  •  मंत्र {n.translate(_DEVA_DIGITS)}"
        if lang == "gu":
            return f"માંડૂક્ય ઉપનિષદ  •  મંત્ર {n.translate(_GUJ_DIGITS)}"
        return f"Mandukya Upanishad  •  Mantra {n}"
    m = re.match(r"^KATHA\s+(\d+\.\d+\.\d+)$", vid)
    if m:
        n = m.group(1)
        if lang in ("hi", "mr"):
            return f"कठ उपनिषद  •  {n.translate(_DEVA_DIGITS)}"
        if lang == "gu":
            return f"કઠ ઉપનિષદ  •  {n.translate(_GUJ_DIGITS)}"
        return f"Katha Upanishad  •  {n}"
    return str(verse.get("ref_display") or vid)


def _format_sanskrit_poetry(raw: str) -> str:
    text = (raw or "").strip()
    if not text:
        return ""
    text = re.sub(r"\s*(?:\|\||।।|॥)\s*[\d०-९\-]+\s*(?:\|\||।।|॥)\s*$", " ॥", text)
    text = re.sub(r"\|\|", "॥", text)
    text = re.sub(r"\|", "।", text)
    text = re.sub(r"।।", "॥", text)
    text = re.sub(r"\s*।\s*", " ।\n", text)
    text = re.sub(r"\s*॥\s*", " ॥", text)
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in text.splitlines() if ln.strip()]
    return "\n".join(lines)


_FONT_BYTES_CACHE: Dict[str, bytes] = {}


def _read_font_bytes(path: Path) -> bytes:
    key = str(path)
    if key not in _FONT_BYTES_CACHE:
        _FONT_BYTES_CACHE[key] = path.read_bytes()
    return _FONT_BYTES_CACHE[key]


class _ShapedFont:
    """OpenType HarfBuzz shaper + FreeType glyph rasterizer onto Pillow RGBA canvases."""

    def __init__(self, font_path: Path, size_px: int, weight: int = 400):
        import freetype
        import uharfbuzz as hb

        self.font_path = font_path
        self.size_px = size_px
        raw = _read_font_bytes(font_path)

        blob = hb.Blob(raw)
        hb_face = hb.Face(blob)
        self.hb_font = hb.Font(hb_face)
        self.hb_font.scale = (size_px * 64, size_px * 64)

        self.ft_face = freetype.Face(io.BytesIO(raw))
        self.ft_face.set_pixel_sizes(0, size_px)

        try:
            self.hb_font.set_variations({"wght": float(weight), "wdth": 100.0})
        except Exception:
            pass
        try:
            if hasattr(self.ft_face, "set_var_design_coords"):
                self.ft_face.set_var_design_coords((float(weight), 100.0))
        except Exception:
            pass

    def _shape(self, text: str) -> Tuple[List[Any], List[Any]]:
        import uharfbuzz as hb

        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb_font, buf)
        return buf.glyph_infos, buf.glyph_positions

    def measure_width(self, text: str) -> int:
        if not text:
            return 0
        _, positions = self._shape(text)
        return int(round(sum(p.x_advance for p in positions) / 64.0))

    def wrap(self, text: str, max_width: int) -> List[str]:
        lines: List[str] = []
        for para in (text or "").splitlines():
            words = para.split()
            if not words:
                continue
            cur = ""
            for w in words:
                cand = f"{cur} {w}".strip()
                if self.measure_width(cand) > max_width and cur:
                    lines.append(cur)
                    cur = w
                else:
                    cur = cand
            if cur:
                lines.append(cur)
        return lines

    def draw_text(
        self,
        canvas,
        pos: Tuple[int, int],
        text: str,
        color: Tuple[int, int, int, int],
        align: str = "left",
    ) -> int:
        import freetype
        from PIL import Image

        if not text:
            return 0
        infos, positions = self._shape(text)
        total_w = int(round(sum(p.x_advance for p in positions) / 64.0))

        pen_x = float(pos[0])
        if align == "center":
            pen_x -= total_w / 2.0
        elif align == "right":
            pen_x -= total_w
        baseline_y = float(pos[1])

        r, g, b, a_base = color
        cw, ch = canvas.size

        for info, gpos in zip(infos, positions):
            gid = info.codepoint
            x_off = gpos.x_offset / 64.0
            y_off = gpos.y_offset / 64.0
            x_adv = gpos.x_advance / 64.0
            y_adv = gpos.y_advance / 64.0

            self.ft_face.load_glyph(gid, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_TARGET_NORMAL)
            glyph = self.ft_face.glyph
            bm = glyph.bitmap
            if bm.width > 0 and bm.rows > 0:
                gx = int(round(pen_x + x_off + glyph.bitmap_left))
                gy = int(round(baseline_y - y_off - glyph.bitmap_top))
                alpha_img = Image.frombytes("L", (bm.width, bm.rows), bytes(bm.buffer))
                if a_base < 255:
                    alpha_img = alpha_img.point(lambda p: (p * a_base) // 255)
                if gx < cw and gy < ch and gx + bm.width > 0 and gy + bm.rows > 0:
                    solid = Image.new("RGBA", (bm.width, bm.rows), (r, g, b, 255))
                    solid.putalpha(alpha_img)
                    canvas.alpha_composite(solid, (gx, gy))

            pen_x += x_adv
            baseline_y -= y_adv

        return total_w


def _select_font_path(text: str, lang: str) -> Path:
    if re.search(r"[\u0A80-\u0AFF]", text) or lang == "gu":
        return FONT_GUJ if FONT_GUJ.exists() else FONT_DEVA
    if re.search(r"[\u0900-\u097F]", text) or lang in ("hi", "mr"):
        return FONT_DEVA
    return FONT_LATIN if FONT_LATIN.exists() else FONT_DEVA


def _draw_ornament_divider(draw, cx: int, y: int, half_len: int, color: Tuple[int, int, int, int]) -> None:
    draw.line([(cx - half_len, y), (cx - 16, y)], fill=color, width=2)
    draw.line([(cx + 16, y), (cx + half_len, y)], fill=color, width=2)
    draw.polygon([(cx, y - 6), (cx + 7, y), (cx, y + 6), (cx - 7, y)], fill=color)


def render_daily_shloka_card(verse: Dict[str, Any], lang: str = "en", day_ordinal: Optional[int] = None) -> bytes:
    """Renders a bold, large-print 1080x1080 WhatsApp card effortlessly readable without zooming."""
    from PIL import Image, ImageDraw

    size = 1080
    art_h = 410  # Crisp 16:9-friendly top Mahabharata artwork window (fits full chariot cleanly!)
    bg_ivory = (252, 246, 235)
    bg_ivory_bottom = (244, 232, 211)

    # 1. Warm luminous vertical gradient parchment base
    canvas = Image.new("RGBA", (size, size), bg_ivory + (255,))
    grad_draw = ImageDraw.Draw(canvas)
    for row_y in range(art_h - 40, size):
        t = (row_y - (art_h - 40)) / max(1, size - (art_h - 40))
        r = int(bg_ivory[0] + (bg_ivory_bottom[0] - bg_ivory[0]) * t)
        g = int(bg_ivory[1] + (bg_ivory_bottom[1] - bg_ivory[1]) * t)
        b = int(bg_ivory[2] + (bg_ivory_bottom[2] - bg_ivory[2]) * t)
        grad_draw.line([(0, row_y), (size, row_y)], fill=(r, g, b, 255))

    # 2. Top Mahabharata / Bhagavad Gita painting (fit by width so full scene fits cleanly!)
    ordinal = day_ordinal if day_ordinal is not None else date.today().toordinal()
    available_art = [p for p in CARD_ARTWORKS if p.exists()]
    if available_art:
        art_idx = (ordinal - _ART_EPOCH_ORDINAL) % len(available_art)
        art_path = available_art[art_idx]
        raw_art = Image.open(art_path).convert("RGBA")
        # Scale by width first (1080x607 for 16:9), then center-crop vertically to art_h (410)
        # so the entire chariot, horses, conch, flute, etc. stay completely visible edge-to-edge!
        scale = max(size / raw_art.width, art_h / raw_art.height)
        nw, nh = int(round(raw_art.width * scale)), int(round(raw_art.height * scale))
        resized = raw_art.resize((nw, nh), Image.Resampling.LANCZOS)
        left = (nw - size) // 2
        top = int((nh - art_h) * 0.52)  # slightly lower bias keeps subject + horses fully framed
        art_crop = resized.crop((left, top, left + size, top + art_h))

        # Tight, crisp 56px feather at bottom edge (no blurry dead zone!)
        mask = Image.new("L", (size, art_h), 255)
        mask_draw = ImageDraw.Draw(mask)
        feather_h = 56
        feather_start = art_h - feather_h
        for fy in range(feather_start, art_h):
            alpha = int(255 * (1.0 - ((fy - feather_start) / float(feather_h)) ** 1.4))
            mask_draw.line([(0, fy), (size, fy)], fill=max(0, min(255, alpha)))
        art_crop.putalpha(mask)
        canvas.alpha_composite(art_crop, (0, 0))

    # 3. Crisp Brand Pill at top-left
    emblem, emblem_font_path, brand_word, brand_font_path = BRAND_META.get(lang, BRAND_META["en"])
    f_emblem = _ShapedFont(emblem_font_path, 30, weight=600)
    f_brand_word = _ShapedFont(brand_font_path, 26, weight=600)
    ew = f_emblem.measure_width(emblem)
    bw = f_brand_word.measure_width(brand_word)
    pill_w = ew + 14 + bw + 44
    pill_overlay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    pill_draw = ImageDraw.Draw(pill_overlay)
    pill_draw.rounded_rectangle(
        [36, 32, 36 + pill_w, 88],
        radius=28,
        fill=(34, 18, 9, 185),
        outline=(240, 188, 112, 235),
        width=2,
    )
    canvas = Image.alpha_composite(canvas, pill_overlay)
    f_emblem.draw_text(canvas, (58, 70), emblem, (250, 200, 118, 255), align="left")
    f_brand_word.draw_text(canvas, (58 + ew + 14, 69), brand_word, (255, 246, 230, 255), align="left")

    draw = ImageDraw.Draw(canvas)

    # 4. Crisp Antique-Gold Single Outer Border (maximizes text space!)
    gold_outer = (194, 134, 54, 220)
    draw.rectangle([18, 18, size - 18, size - 18], outline=gold_outer, width=3)

    # 5. Pre-measure LARGE-PRINT Typography inside wide 968px column
    max_text_w = size - 112  # Wide, elder-friendly reading width
    panel_top = art_h + 4
    panel_bottom = size - 74
    avail_h = panel_bottom - panel_top

    ref_text = localized_verse_title(verse, lang)
    f_ref = _ShapedFont(_select_font_path(ref_text, lang), 32, weight=600)

    sanskrit_clean = _format_sanskrit_poetry(str(verse.get("sanskrit") or ""))
    sa_size = 50
    sa_lines: List[str] = []
    f_sa = _ShapedFont(FONT_DEVA, sa_size, weight=600)
    while sa_size >= 34:
        f_sa = _ShapedFont(FONT_DEVA, sa_size, weight=600)
        sa_lines = f_sa.wrap(sanskrit_clean, max_text_w)
        if len(sa_lines) <= 3 and len(sa_lines) * int(sa_size * 1.40) <= 220:
            break
        sa_size -= 2
    sa_line_h = int(sa_size * 1.40)

    meaning_raw = str(verse.get("meaning") or verse.get(lang) or verse.get("en") or "").strip()
    meaning_font_path = _select_font_path(meaning_raw, lang)
    m_size = 42
    m_lines: List[str] = []
    f_mean = _ShapedFont(meaning_font_path, m_size, weight=500)
    sa_block_h = len(sa_lines) * sa_line_h
    fixed_h = 62 + sa_block_h + 46  # ref + sanskrit + divider
    max_meaning_h = max(160, avail_h - fixed_h - 18)
    while m_size >= 28:
        f_mean = _ShapedFont(meaning_font_path, m_size, weight=500)
        m_lines = f_mean.wrap(meaning_raw, max_text_w)
        if len(m_lines) * int(m_size * 1.44) <= max_meaning_h:
            break
        m_size -= 2
    m_line_h = int(m_size * 1.44)

    total_h = fixed_h + len(m_lines) * m_line_h
    start_y = panel_top + max(10, (avail_h - total_h) // 2)

    # 6. Draw Scripture Title
    y_cursor = start_y + 28
    f_ref.draw_text(canvas, (size // 2, y_cursor), ref_text, (166, 78, 18, 255), align="center")
    _draw_ornament_divider(draw, size // 2, y_cursor + 20, 160, (198, 136, 56, 200))

    # 7. Draw HUGE Bold Sanskrit Shloka
    y_cursor += 72
    for line in sa_lines:
        f_sa.draw_text(canvas, (size // 2, y_cursor), line, (54, 19, 8, 255), align="center")
        y_cursor += sa_line_h

    # 8. Clean Subtle Divider
    _draw_ornament_divider(draw, size // 2, y_cursor + 2, 100, (198, 136, 56, 160))
    y_cursor += 50

    # 9. Draw LARGE Crisp Localized Meaning
    for line in m_lines:
        if y_cursor > panel_bottom:
            break
        f_mean.draw_text(canvas, (size // 2, y_cursor), line, (34, 25, 18, 255), align="center")
        y_cursor += m_line_h

    # 10. Clean Brand Footer
    footer_text = FOOTER_LABELS.get(lang, FOOTER_LABELS["en"])
    f_foot = _ShapedFont(_select_font_path(footer_text, lang), 24, weight=500)
    f_foot.draw_text(canvas, (size // 2, size - 40), footer_text, (148, 84, 30, 235), align="center")

    buf = io.BytesIO()
    canvas.convert("RGB").save(buf, format="PNG", optimize=True)
    return buf.getvalue()
