# Cloudflare Browser Run Demo

Demo minima de la API REST de [Cloudflare Browser Rendering](https://developers.cloudflare.com/browser-run/)
(antes "Browser Rendering", ahora "Browser Run"): renderiza una pagina en el edge
de Cloudflare (ejecutando su JavaScript) y te devuelve **Markdown limpio** o datos
extraidos por **selector CSS**. Util para pipelines de IA/RAG sobre sitios
JS-heavy sin montar tu propio Puppeteer/Playwright.

## Que demuestra

Un CLI en Python (httpx) con dos subcomandos sobre los endpoints REST:

- `markdown <url>` -> endpoint `/markdown`: pagina renderizada a Markdown.
- `scrape <url> <selector...>` -> endpoint `/scrape`: texto de los elementos que
  matchean cada selector CSS.

## Requisitos

- Python 3.10+
- Una cuenta de Cloudflare (el **free tier** sirve) con:
  - `CF_ACCOUNT_ID` (Account ID del dashboard)
  - `CF_API_TOKEN` (token con permiso **Browser Rendering**)

## Setup

```sh
pip install -r requirements.txt
cp .env.example .env
# edita .env con tu CF_ACCOUNT_ID y CF_API_TOKEN
```

## Uso

```sh
# Pagina renderizada a Markdown
python cf_browser_run.py markdown https://example.com

# Extraer titulos y enlaces por selector CSS
python cf_browser_run.py scrape https://example.com h1 a
```

## Como funciona

Ambos endpoints son POST a:

```
https://api.cloudflare.com/client/v4/accounts/<accountId>/browser-rendering/<endpoint>
```

con header `Authorization: Bearer <apiToken>` y cuerpo JSON. La respuesta llega
como `{ "success": true, "result": ... }`.

El endpoint `/markdown` acepta `url` o `html`; `/scrape` acepta `url` +
`elements` (lista de `{ "selector": "..." }`).

## Notas

- Las credenciales viven SOLO en `.env` (ignorado por git). Nunca las commitees.
- Cloudflare tambien expone `/scrape`, `/screenshot`, `/pdf`, `/snapshot` y un
  endpoint `/crawl` (sigue links de un sitio entero); aqui se demuestran los dos
  mas utiles para ingestion de contenido.

## Licencia

MIT. Ver [LICENSE](./LICENSE).
