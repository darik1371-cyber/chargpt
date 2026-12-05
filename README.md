# Persian PDF Engine

A self-hostable PDF API for Persian/Arabic documents. It uses FastAPI and ReportLab, with Arabic shaping and bidirectional text support.

## Deploy on Railway

1. Create a Railway project and deploy this public GitHub repository: `darik1371-cyber/chargpt`.
2. Railway detects the root `Dockerfile` automatically.
3. Add a service variable named `API_KEY` with a long random secret. Do not commit this value to GitHub.
4. Set the healthcheck path to `/health` (also defined in `railway.toml`).
5. Generate a public domain in the service's Networking settings.

Railway builds and deploys new commits from the connected branch automatically.

## Local Docker run

```bash
docker build -t persian-pdf-engine .
docker run --rm -p 8000:8000 \
  -e API_KEY='replace-with-a-long-random-secret' \
  persian-pdf-engine
```

The container installs Noto Arabic fonts from Debian packages. The default font path is `/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf`.

## API

- `GET /health` — health endpoint (no key required)
- `POST /v1/pdf` — create a PDF; returns `application/pdf`

Send the secret in the `X-API-Key` header.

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

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `API_KEY` | required for PDF endpoint | API authentication secret |
| `FONT_PATH` | Debian Noto Naskh Arabic path | Persian-capable TTF font |
| `MAX_TEXT_CHARS` | `100000` | Request text-size limit |
| `PORT` | Railway-provided / 8000 locally | HTTP listen port |

## Security

The GitHub repository is public by choice. Never commit API keys, passwords, private reports, or other secrets. The PDF endpoint rejects requests until an API key is configured.
