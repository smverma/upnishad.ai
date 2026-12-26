"""Editorial-grade Daily Shloka + 12 Rotating Mahabharata & Gita Artwork Card Renderer (Iteration 2).

Key quality guarantees:
- Genuine OpenType Indic shaping via `uharfbuzz` + `freetype-py` (flawless Devanagari,
  Marathi, Sanskrit, and Gujarati conjuncts/matras on minimal Cloud Run containers).
- Luminous 4:5 portrait poster (1080x1350): radiant Mahabharata/Gita painting on top
  feathered into warm royal ivory parchment below, balanced vertically with zero awkward
  whitespace, poetic Sanskrit line-breaking, localized scripture title, and a warm
  1-line daily-life takeaway box engineered for Indian family WhatsApp sharing.
"""

from datetime import date
import io
from pathlib import Path
import re
from typing import Any, Dict, List, Optional, Tuple

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
ASSETS_DIR = ROOT_DIR / "frontend" / "assets"
FONTS_DIR = ROOT_DIR / "app" / "assets" / "fonts"

# 12 rotating Mahabharata, Bhagavad Gita & sacred Indian heritage artworks
CARD_ARTWORKS = [
    ASSETS_DIR / "maha-01-chariot-sunrise.webp",
    ASSETS_DIR / "maha-02-flute-peacock.webp",
    ASSETS_DIR / "maha-03-panchajanya-conch.webp",
    ASSETS_DIR / "maha-04-gandiva-wheel.webp",
    ASSETS_DIR / "maha-05-gita-manuscript.webp",
    ASSETS_DIR / "maha-06-yamuna-aarti.webp",
    ASSETS_DIR / "maha-07-himalaya-sunrise.webp",
    ASSETS_DIR / "maha-08-lotus-pond-dawn.webp",
    ASSETS_DIR / "hero-1-kurukshetra.webp",
    ASSETS_DIR / "hero-2-ganga.webp",
    ASSETS_DIR / "hero-3-diya.webp",
    ASSETS_DIR / "hero-4-banyan.webp",
]

FONT_DEVA = FONTS_DIR / "NotoSerifDevanagari.ttf"
FONT_GUJ = FONTS_DIR / "NotoSansGujarati.ttf"
FONT_LATIN = FONTS_DIR / "NotoSerif.ttf"

# Split emblem + brand word so each renders in its native crisp typeface (zero tofu!)
BRAND_META = {
    "en": ("ॐ", FONT_DEVA, "GITASAAR", FONT_LATIN),
    "hi": ("ॐ", FONT_DEVA, "गीतासार", FONT_DEVA),
    "mr": ("ॐ", FONT_DEVA, "गीतासार", FONT_DEVA),
    "gu": ("ૐ", FONT_GUJ, "ગીતાસાર", FONT_GUJ),
}

TAKEAWAY_PREFIX = {
    "en": "Today's Essence:",
    "hi": "आज का सूत्र:",
    "mr": "आजचा विचार:",
    "gu": "આજનો સાર:",
}

FOOTER_LABELS = {
    "en": "GitaSaar  •  Daily Bhagavad Gita & Sacred Shlokas",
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
    "SHLOKA 6": {"en": "Saha Nāvavatu", "hi": "सह नाववतु", "mr": "सह नाववतु", "gu": "સહ નાવवતુ"},
    "SHLOKA 7": {"en": "Vidyā Dadāti Vinayam", "hi": "विद्या ददाति विनयम्", "mr": "विद्या ददाति विनयम्", "gu": "વિદ્યા દદાતિ વિનયમ્"},
    "SHLOKA 8": {"en": "Ahiṁsā Paramo Dharmaḥ", "hi": "अहिंसा परमो धर्मः", "mr": "अहिंसा परमो धर्मः", "gu": "અહિંસા પરમો ધર્મઃ"},
}
# Ensure pure Gujarati script for SHLOKA 6
FAMOUS_TITLES["SHLOKA 6"]["gu"] = "સહ નાવવતુ"

_DEVA_DIGITS = str.maketrans("0123456789", "०१२३४५६७८९")
_GUJ_DIGITS = str.maketrans("0123456789", "૦૧૨૩૪૫૬૭૮૯")


def localized_verse_title(verse: Dict[str, Any], lang: str) -> str:
    """Returns a warm, properly localized scripture title (never English on HI/MR/GU cards)."""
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
    """Cleans CSV pipe artifacts (`|| 20 ||`, `|अजो`) into graceful Devanagari poetic lines."""
    text = (raw or "").strip()
    if not text:
        return ""
    # Strip trailing verse numbers like `|| 20 ||`, `||20||`, `।। 20 ।।`, `॥२०॥`
    text = re.sub(r"\s*(?:\|\||।।|॥)\s*[\d०-९\-]+\s*(?:\|\||।।|॥)\s*$", " ॥", text)
    # Normalize ASCII pipes to authentic Devanagari dandas
    text = re.sub(r"\|\|", "॥", text)
    text = re.sub(r"\|", "।", text)
    text = re.sub(r"।।", "॥", text)
    # Put a clean poetic line break after single danda (half-verse)
    text = re.sub(r"\s*।\s*", " ।\n", text)
    text = re.sub(r"\s*॥\s*", " ॥", text)
    # Collapse accidental extra spaces per line
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in text.splitlines() if ln.strip()]
    return "\n".join(lines)


# ------------------------------------------------------------------
# HarfBuzz + FreeType Indic-Perfect Text Shaper & Blitter
# ------------------------------------------------------------------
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
        """Draws HarfBuzz-shaped text with baseline at pos[1]. Returns rendered width."""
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
    """Draws a serene heritage line divider with a centered diamond jewel."""
    draw.line([(cx - half_len, y), (cx - 18, y)], fill=color, width=2)
    draw.line([(cx + 18, y), (cx + half_len, y)], fill=color, width=2)
    draw.polygon([(cx, y - 6), (cx + 7, y), (cx, y + 6), (cx - 7, y)], fill=color)


def _draw_corner_flourish(draw, x: int, y: int, dx: int, dy: int, color: Tuple[int, int, int, int]) -> None:
    draw.line([(x, y), (x + dx * 30, y)], fill=color, width=3)
    draw.line([(x, y), (x, y + dy * 30)], fill=color, width=3)


def _get_daily_takeaway(verse: Dict[str, Any], lang: str) -> str:
    """Pulls a concise 1-line practical daily essence from zero-LLM cached commentaries."""
    try:
        from app.rag.engine import get_cached_verse_commentary

        comm = get_cached_verse_commentary(verse, lang, depth="practical")
        return (comm.get("daily_life") or "").strip()
    except Exception:
        return ""


def render_daily_shloka_card(verse: Dict[str, Any], lang: str = "en", day_ordinal: Optional[int] = None) -> bytes:
    """Renders a radiant 1080x1350 editorial devotional poster with perfect Indic shaping."""
    from PIL import Image, ImageDraw

    width, height = 1080, 1350
    art_h = 605  # Generous unobscured Mahabharata / Gita painting window
    bg_ivory = (251, 245, 233)
    bg_ivory_bottom = (242, 230, 208)

    # 1. Warm luminous vertical gradient parchment base
    canvas = Image.new("RGBA", (width, height), bg_ivory + (255,))
    grad_draw = ImageDraw.Draw(canvas)
    for row_y in range(art_h - 80, height):
        t = (row_y - (art_h - 80)) / max(1, height - (art_h - 80))
        r = int(bg_ivory[0] + (bg_ivory_bottom[0] - bg_ivory[0]) * t)
        g = int(bg_ivory[1] + (bg_ivory_bottom[1] - bg_ivory[1]) * t)
        b = int(bg_ivory[2] + (bg_ivory_bottom[2] - bg_ivory[2]) * t)
        grad_draw.line([(0, row_y), (width, row_y)], fill=(r, g, b, 255))

    # 2. Top Mahabharata / Bhagavad Gita artwork (bright, crisp, smoothly feathered bottom)
    ordinal = day_ordinal if day_ordinal is not None else date.today().toordinal()
    available_art = [p for p in CARD_ARTWORKS if p.exists()]
    if available_art:
        art_path = available_art[ordinal % len(available_art)]
        raw_art = Image.open(art_path).convert("RGBA")
        scale = max(width / raw_art.width, art_h / raw_art.height)
        nw, nh = int(round(raw_art.width * scale)), int(round(raw_art.height * scale))
        resized = raw_art.resize((nw, nh), Image.Resampling.LANCZOS)
        left = (nw - width) // 2
        top = (nh - art_h) // 2
        art_crop = resized.crop((left, top, left + width, top + art_h))

        mask = Image.new("L", (width, art_h), 255)
        mask_draw = ImageDraw.Draw(mask)
        feather_h = 135
        feather_start = art_h - feather_h
        for fy in range(feather_start, art_h):
            alpha = int(255 * (1.0 - ((fy - feather_start) / float(feather_h)) ** 1.5))
            mask_draw.line([(0, fy), (width, fy)], fill=max(0, min(255, alpha)))
        art_crop.putalpha(mask)
        canvas.alpha_composite(art_crop, (0, 0))

    # 3. Floating translucent brand capsule (separate native emblem + brand fonts -> ZERO tofu!)
    emblem, emblem_font_path, brand_word, brand_font_path = BRAND_META.get(lang, BRAND_META["en"])
    f_emblem = _ShapedFont(emblem_font_path, 28, weight=600)
    f_brand_word = _ShapedFont(brand_font_path, 24, weight=600)
    ew = f_emblem.measure_width(emblem)
    bw = f_brand_word.measure_width(brand_word)
    pill_w = ew + 14 + bw + 44
    pill_overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    pill_draw = ImageDraw.Draw(pill_overlay)
    pill_draw.rounded_rectangle(
        [48, 44, 48 + pill_w, 96],
        radius=26,
        fill=(34, 18, 9, 178),
        outline=(238, 186, 112, 225),
        width=2,
    )
    canvas = Image.alpha_composite(canvas, pill_overlay)
    f_emblem.draw_text(canvas, (70, 80), emblem, (248, 198, 116, 255), align="left")
    f_brand_word.draw_text(canvas, (70 + ew + 14, 79), brand_word, (255, 246, 230, 255), align="left")

    draw = ImageDraw.Draw(canvas)

    # 4. Antique-gold double manuscript border & bottom corner flourishes
    gold_outer = (194, 134, 54, 215)
    gold_inner = (194, 134, 54, 90)
    draw.rectangle([28, 28, width - 28, height - 28], outline=gold_outer, width=3)
    draw.rectangle([40, 40, width - 40, height - 40], outline=gold_inner, width=1)
    _draw_corner_flourish(draw, 44, height - 44, 1, -1, gold_outer)
    _draw_corner_flourish(draw, width - 44, height - 44, -1, -1, gold_outer)

    # 5. Pre-measure all text blocks so we vertically balance the parchment panel cleanly!
    max_text_w = width - 168
    panel_top = art_h - 14
    panel_bottom = height - 96  # leaves generous breathing room for footer
    avail_h = panel_bottom - panel_top

    ref_text = localized_verse_title(verse, lang)
    f_ref = _ShapedFont(_select_font_path(ref_text, lang), 27, weight=600)

    sanskrit_clean = _format_sanskrit_poetry(str(verse.get("sanskrit") or ""))
    sa_size = 40
    sa_lines: List[str] = []
    f_sa = _ShapedFont(FONT_DEVA, sa_size, weight=600)
    while sa_size >= 26:
        f_sa = _ShapedFont(FONT_DEVA, sa_size, weight=600)
        sa_lines = f_sa.wrap(sanskrit_clean, max_text_w)
        if len(sa_lines) * int(sa_size * 1.46) <= 235:
            break
        sa_size -= 2
    sa_line_h = int(sa_size * 1.46)

    meaning_raw = str(verse.get("meaning") or verse.get(lang) or verse.get("en") or "").strip()
    meaning_font_path = _select_font_path(meaning_raw, lang)
    m_size = 31
    m_lines: List[str] = []
    f_mean = _ShapedFont(meaning_font_path, m_size, weight=400)
    while m_size >= 22:
        f_mean = _ShapedFont(meaning_font_path, m_size, weight=400)
        m_lines = f_mean.wrap(meaning_raw, max_text_w)
        if len(m_lines) * int(m_size * 1.50) <= 210:
            break
        m_size -= 2
    m_line_h = int(m_size * 1.50)

    # Optional concise daily-life essence callout (makes the morning card immediately actionable & share-worthy!)
    takeaway_raw = _get_daily_takeaway(verse, lang)
    takeaway_prefix = TAKEAWAY_PREFIX.get(lang, TAKEAWAY_PREFIX["en"])
    t_lines: List[str] = []
    f_take = _ShapedFont(_select_font_path(takeaway_raw, lang), 23, weight=500)
    t_line_h = 34
    t_box_h = 0
    if takeaway_raw:
        full_take = f"{takeaway_prefix} {takeaway_raw}"
        t_lines = f_take.wrap(full_take, max_text_w - 48)[:3]
        if t_lines:
            t_box_h = 24 + len(t_lines) * t_line_h + 6

    # Compute total block height and center vertically inside [panel_top, panel_bottom]
    ref_block_h = 62  # ref text + generous gap + ornament
    sa_block_h = len(sa_lines) * sa_line_h
    mid_div_h = 54
    m_block_h = len(m_lines) * m_line_h
    take_gap = 26 if t_box_h else 0
    total_content_h = ref_block_h + sa_block_h + mid_div_h + m_block_h + take_gap + t_box_h

    # If tight, omit takeaway box so meaning & shloka always stay airy and uncrowded
    if total_content_h > avail_h - 16 and t_box_h:
        t_lines = []
        t_box_h = 0
        take_gap = 0
        total_content_h = ref_block_h + sa_block_h + mid_div_h + m_block_h

    start_y = panel_top + max(18, (avail_h - total_content_h) // 2)

    # 6. Draw Localized Scripture Reference + Generous Ornament Divider
    y_cursor = start_y + 24
    f_ref.draw_text(canvas, (width // 2, y_cursor), ref_text, (166, 82, 22, 255), align="center")
    _draw_ornament_divider(draw, width // 2, y_cursor + 24, 155, (198, 136, 56, 195))

    # 7. Draw Complete Poetic Sanskrit Shloka
    y_cursor += 74
    for line in sa_lines:
        f_sa.draw_text(canvas, (width // 2, y_cursor), line, (62, 24, 12, 255), align="center")
        y_cursor += sa_line_h

    # 8. Draw Mid Ornament Divider
    _draw_ornament_divider(draw, width // 2, y_cursor + 4, 96, (198, 136, 56, 150))
    y_cursor += mid_div_h

    # 9. Draw Localized Plain Meaning
    for line in m_lines:
        f_mean.draw_text(canvas, (width // 2, y_cursor), line, (46, 36, 28, 255), align="center")
        y_cursor += m_line_h

    # 10. Draw Warm Subtle Daily Essence Callout Box
    if t_lines and t_box_h:
        box_top = y_cursor + 4
        box_left = 84
        box_right = width - 84
        box_bottom = box_top + t_box_h
        box_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        bd = ImageDraw.Draw(box_layer)
        bd.rounded_rectangle(
            [box_left, box_top, box_right, box_bottom],
            radius=16,
            fill=(184, 93, 25, 22),
            outline=(198, 136, 56, 110),
            width=2,
        )
        canvas = Image.alpha_composite(canvas, box_layer)
        ty = box_top + 38
        for tln in t_lines:
            f_take.draw_text(canvas, (width // 2, ty), tln, (116, 54, 16, 245), align="center")
            ty += t_line_h

    # 11. Quiet Branded Footer
    footer_text = FOOTER_LABELS.get(lang, FOOTER_LABELS["en"])
    f_foot = _ShapedFont(_select_font_path(footer_text, lang), 22, weight=500)
    f_foot.draw_text(canvas, (width // 2, height - 58), footer_text, (148, 86, 34, 230), align="center")

    buf = io.BytesIO()
    canvas.convert("RGB").save(buf, format="PNG", optimize=True)
    return buf.getvalue()
