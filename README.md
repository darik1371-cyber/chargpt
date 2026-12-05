# Persian PDF Engine

A small, self-hostable PDF API for Persian/Arabic documents. It uses FastAPI and ReportLab, with Arabic shaping and bidirectional text support.

## Features

- Generate downloadable PDF files from JSON
- Persian/Arabic shaping and RTL paragraph direction
- Right-aligned paragraphs and tables
- Health endpoint
- Optional API-key protection
- Docker deployment

## Run with Docker

1. Place a licensed Persian-capable TrueType font at `./fonts/NotoNaskhArabic-Regular.ttf`.
2. Build and run:

```bash
docker build -t persian-pdf-engine .
docker run --rm -p 8000:8000 \
  -e API_KEY='replace-with-a-long-random-secret' \
  -v "$PWD/fonts:/fonts:ro" \
  persian-pdf-engine
```

The service listens on port 8000. Interactive API docs are at `/docs`.

## API

- `GET /health` — health check
- `POST /v1/pdf` — create a PDF; returns `application/pdf`

Example request:

```json
{
  "title": "گزارش نمونه",
  "subtitle": "خروجی آزمایشی",
  "paragraphs": [
    "این یک متن فارسی برای آزمایش راست‌چین بودن PDF است.",
    "عددها و نمادهای لاتین مانند BTC/USDT نیز قابل استفاده‌اند."
  ],
  "table": {
    "headers": ["دارایی", "قیمت", "تغییر"],
    "rows": [
      ["بیت‌کوین", "44,500", "-2.8٪"],
      ["طلا", "3,820", "+0.4٪"]
    ]
  }
}
```

If `API_KEY` is set, send it in the `X-API-Key` header.

## Font

The font file is intentionally not committed. Add a font you are licensed to use, such as Noto Naskh Arabic, to the mounted `fonts` directory. Set `FONT_PATH` if you use another path.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `API_KEY` | empty | If set, requires `X-API-Key` |
| `FONT_PATH` | `/fonts/NotoNaskhArabic-Regular.ttf` | Persian-capable TTF font |
| `MAX_TEXT_CHARS` | `100000` | Request text-size limit |

## Deployment

This repository contains the application and Docker image definition. It does not itself provide an always-on server. Deploy the container to a cloud host (or a VPS) and configure its environment variables and persistent font mount there.

## Security

Do not commit API keys, passwords, private reports, or other secrets. The repository is currently public.
