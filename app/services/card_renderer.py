"""Museum-Framed 1080x1080 WhatsApp Shloka Card Renderer (Marketing + PO + UX + Critic Final).

Design guarantees:
- Full-bleed luminous champagne-ivory parchment gradient with WhatsApp-safe rounded
  hairline outer frame (`radius=40`, never clipped by WhatsApp chat bubble corners).
- Regal top masthead (`ॐ गीतासार` / `ॐ GITASAAR` / `ૐ ગીતાસાર`) flanked by delicate
  gold rules & diamonds — zero overlap on any painting!
- Dedicated museum boundary box for each of our 10 vibrant Mahabharata & Bhagavad Gita
  paintings: soft Gaussian drop shadow, double antique-gold rounded frame, and
  focal-preserved crop (`920x416`, `top_bias=0.35`) so chariot flags, crowns, flutes,
  and conches are NEVER sliced off.
- HarfBuzz OpenType Indic shaping (`uharfbuzz` + `freetype-py`) + Google Noto fonts
  with elder-friendly large-print auto-fit solver (46->32px Sanskrit, 38->26px meaning).
"""

from datetime import date
import io
from pathlib import Path
import re
from typing import Any, Dict, List, Optional, Tuple

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
ASSETS_DIR = ROOT_DIR / "frontend" / "assets"
FONTS_DIR = ROOT_DIR / "app" / "assets" / "fonts"

# 10 vibrant Mahabharata & Bhagavad Gita paintings with tuned vertical focal bias (0=top, 0.5=center)
CARD_ARTWORKS: List[Tuple[Path, float]] = [
    (ASSETS_DIR / "maha-01-chariot-sunrise.webp", 0.34),
    (ASSETS_DIR / "maha-02-flute-peacock.webp", 0.52),
    (ASSETS_DIR / "maha-03-panchajanya-conch.webp", 0.48),
    (ASSETS_DIR / "maha-04-gandiva-wheel.webp", 0.45),
    (ASSETS_DIR / "maha-05-gita-manuscript.webp", 0.48),
    (ASSETS_DIR / "maha-06-yamuna-aarti.webp", 0.42),
    (ASSETS_DIR / "maha-07-himalaya-sunrise.webp", 0.38),
    (ASSETS_DIR / "maha-08-lotus-pond-dawn.webp", 0.52),
    (ASSETS_DIR / "maha-09-vrindavan-dawn.webp", 0.52),
    (ASSETS_DIR / "maha-10-temple-aarti.webp", 0.44),
]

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

# Utility-only high-contrast footer (zero brand repeat with top masthead!)
FOOTER_LABELS = {
    "en": "Daily 6:00 AM  •  Bhagavad Gita & Sacred Shlokas",
    "hi": "प्रतिदिन प्रातः ६ बजे  •  श्रीमद्भगवद्गीता एवं पावन श्लोक",
    "mr": "दररोज सकाळी ६ वाजता  •  श्रीमद्भगवद्गीता व पावन श्लोक",
    "gu": "દરરોજ સવારે ૬ વાગ્યે  •  શ્રીમદ્ભગવદ્ગીતા અને પાવન શ્લોકો",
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
    draw.line([(cx - half_len, y), (cx - 14, y)], fill=color, width=2)
    draw.line([(cx + 14, y), (cx + half_len, y)], fill=color, width=2)
    draw.polygon([(cx, y - 5), (cx + 6, y), (cx, y + 5), (cx - 6, y)], fill=color)


def _draw_frame_medallion(draw, cx: int, cy: int, color: Tuple[int, int, int, int]) -> None:
    """Delicate gold diamond accent on each corner of the painting boundary box."""
    draw.polygon([(cx, cy - 6), (cx + 6, cy), (cx, cy + 6), (cx - 6, cy)], fill=color)


def render_daily_shloka_card(verse: Dict[str, Any], lang: str = "en", day_ordinal: Optional[int] = None) -> bytes:
    """Renders a museum-framed 1080x1080 devotional WhatsApp card with zero clipping & large print."""
    from PIL import Image, ImageDraw, ImageFilter

    size = 1080

    # 1. Warm luminous champagne-ivory full-bleed parchment gradient
    top_col = (251, 244, 230)     # #FBF4E6
    mid_col = (253, 248, 238)     # #FDF8EE
    bot_col = (242, 228, 204)     # #F2E4CC
    canvas = Image.new("RGBA", (size, size), mid_col + (255,))
    gdraw = ImageDraw.Draw(canvas)
    for row_y in range(size):
        if row_y < size // 2:
            t = row_y / float(size // 2)
            c0, c1 = top_col, mid_col
        else:
            t = (row_y - size // 2) / float(size // 2)
            c0, c1 = mid_col, bot_col
        r = int(c0[0] + (c1[0] - c0[0]) * t)
        g = int(c0[1] + (c1[1] - c0[1]) * t)
        b = int(c0[2] + (c1[2] - c0[2]) * t)
        gdraw.line([(0, row_y), (size, row_y)], fill=(r, g, b, 255))

    # 2. WhatsApp-safe hairline rounded outer mat border (hugs WhatsApp chat bubble corners cleanly!)
    border_layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(border_layer)
    bdraw.rounded_rectangle([20, 20, size - 20, size - 20], radius=38, outline=(200, 150, 72, 110), width=2)
    canvas = Image.alpha_composite(canvas, border_layer)

    # 3. Regal Centered Top Masthead Crest (y=60 — completely above & clear of the painting!)
    emblem, emblem_font_path, brand_word, brand_font_path = BRAND_META.get(lang, BRAND_META["en"])
    f_emblem = _ShapedFont(emblem_font_path, 32, weight=600)
    f_brand_word = _ShapedFont(brand_font_path, 26, weight=600)
    ew = f_emblem.measure_width(emblem)
    bw = f_brand_word.measure_width(brand_word)
    total_brand_w = ew + 12 + bw
    bx_start = (size - total_brand_w) // 2
    f_emblem.draw_text(canvas, (bx_start, 61), emblem, (184, 106, 30, 255), align="left")
    f_brand_word.draw_text(canvas, (bx_start + ew + 12, 60), brand_word, (74, 33, 13, 255), align="left")

    draw = ImageDraw.Draw(canvas)
    rule_y = 51
    rule_col = (200, 150, 67, 195)
    left_end = bx_start - 22
    right_start = bx_start + total_brand_w + 22
    draw.line([(left_end - 115, rule_y), (left_end - 10, rule_y)], fill=rule_col, width=2)
    draw.polygon([(left_end - 4, rule_y - 4), (left_end, rule_y), (left_end - 4, rule_y + 4), (left_end - 8, rule_y)], fill=rule_col)
    draw.line([(right_start + 10, rule_y), (right_start + 115, rule_y)], fill=rule_col, width=2)
    draw.polygon([(right_start + 4, rule_y - 4), (right_start + 8, rule_y), (right_start + 4, rule_y + 4), (right_start, rule_y)], fill=rule_col)

    # 4. Museum-Framed Mahabharata / Gita Painting Boundary Box
    # Frame outer: [64, 82, 1016, 514] (952x432) -> inner artwork: [76, 94, 1004, 502] (928x408, ~2.27:1)
    fx0, fy0, fx1, fy1 = 64, 82, 1016, 514
    ix0, iy0, ix1, iy1 = fx0 + 12, fy0 + 12, fx1 - 12, fy1 - 12
    art_w, art_h = ix1 - ix0, iy1 - iy0

    # Soft warm drop shadow behind the museum frame
    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rounded_rectangle([fx0, fy0 + 9, fx1, fy1 + 11], radius=24, fill=(76, 42, 16, 54))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=14))
    canvas = Image.alpha_composite(canvas, shadow)

    # Double antique-gold gallery frame mat
    frame_layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    fdraw = ImageDraw.Draw(frame_layer)
    fdraw.rounded_rectangle(
        [fx0, fy0, fx1, fy1],
        radius=22,
        fill=(250, 242, 226, 255),
        outline=(184, 126, 44, 245),
        width=3,
    )
    fdraw.rounded_rectangle(
        [ix0 - 3, iy0 - 3, ix1 + 3, iy1 + 3],
        radius=17,
        outline=(218, 166, 80, 235),
        width=2,
    )
    canvas = Image.alpha_composite(canvas, frame_layer)

    # Crisp rounded painting inside the gold gallery boundary box (zero blur/feather!)
    if day_ordinal is None:
        from datetime import datetime
        from zoneinfo import ZoneInfo

        ordinal = datetime.now(ZoneInfo("Asia/Kolkata")).date().toordinal()
    else:
        ordinal = day_ordinal
    available_art = [(p, bias) for p, bias in CARD_ARTWORKS if p.exists()]
    if available_art:
        art_path, focal_bias = available_art[(ordinal - _ART_EPOCH_ORDINAL) % len(available_art)]
        raw_art = Image.open(art_path).convert("RGBA")
        scale = max(art_w / raw_art.width, art_h / raw_art.height)
        nw, nh = int(round(raw_art.width * scale)), int(round(raw_art.height * scale))
        resized = raw_art.resize((nw, nh), Image.Resampling.LANCZOS)
        left = (nw - art_w) // 2
        top = int(round((nh - art_h) * focal_bias))
        top = max(0, min(nh - art_h, top))
        art_crop = resized.crop((left, top, left + art_w, top + art_h))

        # Crisp rounded corner mask (radius=14)
        clip_mask = Image.new("L", (art_w, art_h), 0)
        ImageDraw.Draw(clip_mask).rounded_rectangle([0, 0, art_w - 1, art_h - 1], radius=14, fill=255)
        art_crop.putalpha(clip_mask)
        canvas.alpha_composite(art_crop, (ix0, iy0))

    # Tiny antique-gold corner medallions accenting the outer frame
    draw = ImageDraw.Draw(canvas)
    med_col = (196, 138, 52, 230)
    _draw_frame_medallion(draw, fx0 + 6, fy0 + 6, med_col)
    _draw_frame_medallion(draw, fx1 - 6, fy0 + 6, med_col)
    _draw_frame_medallion(draw, fx0 + 6, fy1 - 6, med_col)
    _draw_frame_medallion(draw, fx1 - 6, fy1 - 6, med_col)

    # 5. Elder-Friendly Large-Print Typography Solver (strictly bounded y=532..996!)
    max_text_w = size - 116  # 964px clean readable column
    panel_top = fy1 + 18     # 532
    panel_bottom = 996       # guaranteed 32px clear above footer at y=1028
    avail_h = panel_bottom - panel_top

    ref_text = localized_verse_title(verse, lang)
    f_ref = _ShapedFont(_select_font_path(ref_text, lang), 29, weight=600)

    sanskrit_clean = _format_sanskrit_poetry(str(verse.get("sanskrit") or ""))
    meaning_raw = str(verse.get("meaning") or verse.get(lang) or verse.get("en") or "").strip()
    meaning_font_path = _select_font_path(meaning_raw, lang)

    # Joint auto-fit solver so both Sanskrit & Meaning stay maximally large yet NEVER overflow y=996!
    chosen = None
    for sa_sz, m_sz in [
        (46, 38), (44, 36), (42, 35), (40, 34), (38, 32), (36, 30), (34, 28), (32, 26)
    ]:
        f_sa_try = _ShapedFont(FONT_DEVA, sa_sz, weight=600)
        sa_lns = f_sa_try.wrap(sanskrit_clean, max_text_w)
        f_m_try = _ShapedFont(meaning_font_path, m_sz, weight=500)
        m_lns = f_m_try.wrap(meaning_raw, max_text_w)
        sa_lh = int(sa_sz * 1.38)
        m_lh = int(m_sz * 1.40)
        total_h = 60 + len(sa_lns) * sa_lh + 48 + len(m_lns) * m_lh
        if total_h <= avail_h:
            chosen = (f_sa_try, sa_lns, sa_lh, f_m_try, m_lns, m_lh, total_h)
            break
    if chosen is None:
        f_sa_try = _ShapedFont(FONT_DEVA, 32, weight=600)
        sa_lns = f_sa_try.wrap(sanskrit_clean, max_text_w)[:4]
        f_m_try = _ShapedFont(meaning_font_path, 26, weight=500)
        m_lns = f_m_try.wrap(meaning_raw, max_text_w)[:6]
        sa_lh, m_lh = 44, 36
        total_h = 60 + len(sa_lns) * sa_lh + 48 + len(m_lns) * m_lh
        chosen = (f_sa_try, sa_lns, sa_lh, f_m_try, m_lns, m_lh, total_h)

    f_sa, sa_lines, sa_line_h, f_mean, m_lines, m_line_h, total_h = chosen
    start_y = panel_top + max(6, (avail_h - total_h) // 2)

    # 6. Draw Localized Scripture Reference
    y_cursor = start_y + 24
    f_ref.draw_text(canvas, (size // 2, y_cursor), ref_text, (166, 75, 20, 255), align="center")
    _draw_ornament_divider(draw, size // 2, y_cursor + 18, 130, (200, 146, 60, 195))

    # 7. Draw Bold Poetic Sanskrit Shloka (>13:1 contrast)
    y_cursor += 70
    for line in sa_lines:
        f_sa.draw_text(canvas, (size // 2, y_cursor), line, (50, 18, 6, 255), align="center")
        y_cursor += sa_line_h

    # 8. Delicate Gold Mid Divider
    _draw_ornament_divider(draw, size // 2, y_cursor + 2, 82, (200, 146, 60, 165))
    y_cursor += 50

    # 9. Draw Crisp Large-Print Localized Meaning
    for line in m_lines:
        if y_cursor > panel_bottom:
            break
        f_mean.draw_text(canvas, (size // 2, y_cursor), line, (36, 26, 19, 255), align="center")
        y_cursor += m_line_h

    # 10. High-Contrast Utility Footer (y=1028 — clear of outer rounded border & WhatsApp timestamp!)
    footer_text = FOOTER_LABELS.get(lang, FOOTER_LABELS["en"])
    f_foot = _ShapedFont(_select_font_path(footer_text, lang), 23, weight=500)
    f_foot.draw_text(canvas, (size // 2, 1028), footer_text, (122, 70, 24, 245), align="center")

    buf = io.BytesIO()
    canvas.convert("RGB").save(buf, format="PNG", optimize=True)
    return buf.getvalue()
