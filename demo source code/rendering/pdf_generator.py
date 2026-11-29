from __future__ import annotations

import os
import re
from contextlib import closing
from io import BytesIO
from pathlib import Path

from PIL import Image
from pypdfium2 import PdfDocument
from reportlab.lib.colors import black, white
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from barcode_utils import scaled_barcode_segments
from models import AUDIENCE_GIRLS, OrderData, StickerPage


PAGE_WIDTH = 7.5 * inch
PAGE_HEIGHT = 10 * inch
FONT_REGULAR = "Helvetica"
FONT_BOLD = "Helvetica-Bold"
FONT_NARROW = "Helvetica"
FONT_NARROW_BOLD = "Helvetica-Bold"


def register_fonts() -> None:
    global FONT_REGULAR, FONT_BOLD, FONT_NARROW, FONT_NARROW_BOLD

    candidates = {
        "JSCIArial": Path(r"C:\Windows\Fonts\arial.ttf"),
        "JSCIArialBold": Path(r"C:\Windows\Fonts\arialbd.ttf"),
        "JSCIArialNarrow": Path(r"C:\Windows\Fonts\ARIALN.TTF"),
        "JSCIArialNarrowBold": Path(r"C:\Windows\Fonts\ARIALNB.TTF"),
    }
    for name, path in candidates.items():
        if path.exists() and name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name, str(path)))

    if "JSCIArial" in pdfmetrics.getRegisteredFontNames():
        FONT_REGULAR = "JSCIArial"
    if "JSCIArialBold" in pdfmetrics.getRegisteredFontNames():
        FONT_BOLD = "JSCIArialBold"
    if "JSCIArialNarrow" in pdfmetrics.getRegisteredFontNames():
        FONT_NARROW = "JSCIArialNarrow"
    if "JSCIArialNarrowBold" in pdfmetrics.getRegisteredFontNames():
        FONT_NARROW_BOLD = "JSCIArialNarrowBold"


def generate_pdf(order: OrderData, output_path: Path | str) -> Path:
    register_fonts()
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    canvas = Canvas(str(output), pagesize=(PAGE_WIDTH, PAGE_HEIGHT), pageCompression=1)
    canvas.setTitle(
        f"{order.order_number}-{order.reference_number}# Carton Sticker"
    )
    for page in order.pages:
        draw_sticker_page(canvas, page)
        canvas.showPage()
    canvas.save()
    return output


def render_sticker_preview(page: StickerPage, width: int) -> Image.Image:
    register_fonts()
    pdf = BytesIO()
    canvas = Canvas(pdf, pagesize=(PAGE_WIDTH, PAGE_HEIGHT), pageCompression=1)
    draw_sticker_page(canvas, page, allow_invalid_barcodes=True)
    canvas.showPage()
    canvas.save()

    with PdfDocument(pdf.getvalue()) as document:
        with closing(document[0].render(scale=width / PAGE_WIDTH)) as bitmap:
            return bitmap.to_pil().copy()


def draw_sticker_page(
    canvas: Canvas, page: StickerPage, *, allow_invalid_barcodes: bool = False
) -> None:
    canvas.setFillColor(white)
    canvas.rect(0, 0, PAGE_WIDTH, PAGE_HEIGHT, stroke=0, fill=1)

    canvas.setFillColor(black)
    _draw_centered_text(
        canvas,
        page.title,
        659,
        FONT_NARROW_BOLD,
        36,
        24,
        PAGE_WIDTH - 54,
        center_x=PAGE_WIDTH / 2,
    )

    is_girls = page.audience == AUDIENCE_GIRLS
    if is_girls:
        top_barcode = (161, 577, 202, 57)
        item_y = 543
        item_code_y = 510
        coo_y = 478
    else:
        top_barcode = (150, 577, 208, 57)
        item_y = 543
        item_code_y = 510
        coo_y = 478

    _draw_barcode(
        canvas, page.item_id, *top_barcode, allow_invalid=allow_invalid_barcodes
    )
    _draw_centered_text(
        canvas,
        page.item_id,
        item_y,
        FONT_BOLD,
        26,
        18,
        PAGE_WIDTH - 90,
        center_x=270,
    )
    _draw_centered_text(
        canvas,
        "Item Code: ",
        item_code_y,
        FONT_REGULAR,
        25,
        16,
        PAGE_WIDTH - 54,
        bold_text=page.item_code,
        bold_font_name=FONT_BOLD,
    )
    _draw_centered_text(canvas, "COO : BD", coo_y, FONT_BOLD, 25, 18, 250)

    if is_girls:
        _draw_girls_size_box(
            canvas,
            page.eur_size,
            page.uk_size,
            page.third_size,
        )
        order_barcode = (69, 265, 410, 58)
        order_y, box_y, total_y, weight_y = 233, 191, 154, 116
    else:
        _draw_size_box(canvas, page.eur_size, page.uk_size)
        order_barcode = (58, 265, 415, 58)
        order_y, box_y, total_y, weight_y = 233, 191, 154, 116

    _draw_barcode(
        canvas, page.barcode_order_id, *order_barcode, allow_invalid=allow_invalid_barcodes
    )
    _draw_centered_text(
        canvas,
        f"Order ID: {page.barcode_order_id}",
        order_y,
        FONT_REGULAR,
        26,
        17,
        PAGE_WIDTH - 54,
    )
    _draw_centered_text(
        canvas,
        f"Box # : {page.box_number}",
        box_y,
        FONT_REGULAR,
        25,
        17,
        PAGE_WIDTH - 80,
    )
    _draw_centered_text(
        canvas,
        f"Nb Total Boxes : {page.total_boxes}",
        total_y,
        FONT_REGULAR,
        24,
        16,
        PAGE_WIDTH - 70,
    )
    _draw_centered_text(
        canvas,
        f"Weight (kg) : {page.weight_kg}",
        weight_y,
        FONT_REGULAR,
        24,
        16,
        PAGE_WIDTH - 70,
    )

    quantity_box_x = 365
    quantity_box_y = 34
    quantity_box_width = 118
    quantity_box_height = 60
    canvas.setLineWidth(2.2)
    canvas.setStrokeColor(black)
    canvas.rect(
        quantity_box_x,
        quantity_box_y,
        quantity_box_width,
        quantity_box_height,
        stroke=1,
        fill=0,
    )
    _draw_right_aligned_text(
        canvas,
        f"{page.pack_type}:",
        quantity_box_x - 46,
        52,
        FONT_BOLD,
        36,
        22,
        250,
    )
    _draw_centered_text_in_box(
        canvas,
        page.pack_quantity,
        quantity_box_x + quantity_box_width / 2,
        quantity_box_y + quantity_box_height / 2,
        FONT_BOLD,
        35,
        22,
        quantity_box_width - 18,
    )


def get_documents_output_path(
    order_number: str,
    reference_number: str,
    audience: str | None = None,
) -> Path:
    documents = _windows_documents_folder()
    output_dir = documents / "JSCI Carton Sticker Generator ONE"
    group_name = f" {audience.title()}" if audience else ""
    filename = (
        f"{_safe_filename_part(order_number)} - "
        f"{_safe_filename_part(reference_number)} #"
        f"{group_name} Carton Sticker.pdf"
    )
    return output_dir / filename


def _windows_documents_folder() -> Path:
    if os.name == "nt":
        try:
            import ctypes

            buffer = ctypes.create_unicode_buffer(260)
            ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buffer)
            if buffer.value:
                return Path(buffer.value)
        except (AttributeError, OSError):
            pass
    return Path.home() / "Documents"


def _safe_filename_part(value: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", value.strip())
    return cleaned.rstrip(". ") or "Untitled"


def _draw_barcode(
    canvas: Canvas,
    value: str,
    x: float,
    y: float,
    width: float,
    height: float,
    *,
    allow_invalid: bool,
) -> None:
    canvas.setFillColor(black)
    try:
        segments = list(scaled_barcode_segments(value, x, width))
    except ValueError:
        if allow_invalid:
            return
        raise
    for bar_x, bar_width in segments:
        canvas.rect(bar_x, y, bar_width, height, stroke=0, fill=1)


# This file is a demo excerpt. The remaining implementation is private and cannot be shared here.
