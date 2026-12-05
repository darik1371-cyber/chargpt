from __future__ import annotations

import html
import io
import os
import secrets
from typing import Any

import arabic_reshaper
from bidi.algorithm import get_display
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

APP_TITLE = "Persian PDF Engine"
FONT_PATH = os.getenv("FONT_PATH", "/fonts/NotoNaskhArabic-Regular.ttf")
API_KEY = os.getenv("API_KEY", "")
MAX_TEXT_CHARS = int(os.getenv("MAX_TEXT_CHARS", "100000"))

app = FastAPI(title=APP_TITLE, version="0.1.0")
_font_registered = False


class PdfTable(BaseModel):
    headers: list[str] = Field(default_factory=list)
    rows: list[list[str]] = Field(default_factory=list)


class PdfRequest(BaseModel):
    title: str = "گزارش"
    subtitle: str | None = None
    paragraphs: list[str] = Field(default_factory=list)
    table: PdfTable | None = None


def require_api_key(candidate: str | None) -> None:
    if not API_KEY:
        raise HTTPException(status_code=503, detail="Service is not configured: set API_KEY")
    if not secrets.compare_digest(candidate or "", API_KEY):
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


def register_font() -> str:
    global _font_registered
    if not os.path.isfile(FONT_PATH):
        raise HTTPException(
            status_code=503,
            detail=f"Persian font not found. Mount a TTF font at {FONT_PATH} or set FONT_PATH.",
        )
    if not _font_registered:
        pdfmetrics.registerFont(TTFont("Persian", FONT_PATH))
        _font_registered = True
    return "Persian"


def rtl(value: Any) -> str:
    text = str(value)
    shaped = arabic_reshaper.reshape(text)
    visual = get_display(shaped)
    return html.escape(visual)


def build_pdf(payload: PdfRequest) -> bytes:
    font_name = register_font()
    total_chars = len(payload.title) + sum(len(p) for p in payload.paragraphs)
    if payload.subtitle:
        total_chars += len(payload.subtitle)
    if payload.table:
        total_chars += sum(len(str(c)) for c in payload.table.headers)
        total_chars += sum(len(str(c)) for row in payload.table.rows for c in row)
    if total_chars > MAX_TEXT_CHARS:
        raise HTTPException(status_code=413, detail="Document text is too large")

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=42,
        leftMargin=42,
        topMargin=48,
        bottomMargin=48,
        title=payload.title,
        author=APP_TITLE,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "PersianTitle",
        parent=styles["Title"],
        fontName=font_name,
        fontSize=19,
        leading=28,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#183153"),
        spaceAfter=12,
    )
    subtitle_style = ParagraphStyle(
        "PersianSubtitle",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=11,
        leading=19,
        alignment=TA_RIGHT,
        textColor=colors.HexColor("#526174"),
        spaceAfter=16,
    )
    body_style = ParagraphStyle(
        "PersianBody",
        parent=styles["BodyText"],
        fontName=font_name,
        fontSize=10.5,
        leading=19,
        alignment=TA_RIGHT,
        wordWrap="RTL",
        spaceAfter=10,
    )
    cell_style = ParagraphStyle(
        "PersianCell",
        parent=body_style,
        fontSize=9,
        leading=15,
        spaceAfter=0,
    )
    header_style = ParagraphStyle(
        "PersianHeader",
        parent=cell_style,
        textColor=colors.white,
        alignment=TA_CENTER,
    )

    story = [Paragraph(rtl(payload.title), title_style)]
    if payload.subtitle:
        story.append(Paragraph(rtl(payload.subtitle), subtitle_style))
    for paragraph in payload.paragraphs:
        story.append(Paragraph(rtl(paragraph).replace("\n", "<br/>"), body_style))

    if payload.table:
        data: list[list[Any]] = []
        if payload.table.headers:
            data.append([Paragraph(rtl(cell), header_style) for cell in payload.table.headers])
        for row in payload.table.rows:
            data.append([Paragraph(rtl(cell), cell_style) for cell in row])
        if data:
            story.append(Spacer(1, 8))
            table = Table(data, repeatRows=1 if payload.table.headers else 0, hAlign="RIGHT")
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#294766")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C8D1DC")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]))
            story.append(table)

    doc.build(story)
    return buffer.getvalue()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": APP_TITLE, "version": "0.1.0"}


@app.post("/v1/pdf")
def create_pdf(
    payload: PdfRequest,
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
) -> StreamingResponse:
    require_api_key(x_api_key)
    pdf_bytes = build_pdf(payload)
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="document.pdf"'},
    )
