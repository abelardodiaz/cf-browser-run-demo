#!/usr/bin/env python3
"""
cf_browser_run.py - Demo minima de la API REST de Cloudflare Browser Rendering.

Convierte paginas JS-heavy a Markdown o extrae elementos por selector CSS,
usando la API REST de Cloudflare Browser Rendering (Browser Run). Util para
pipelines de IA/RAG: renderizas la pagina en el edge de Cloudflare y recibes
Markdown limpio o datos estructurados.

Requiere (el free tier sirve):
  - CF_ACCOUNT_ID
  - CF_API_TOKEN   (token con permiso Browser Rendering)

Definelos en un archivo .env (ver .env.example).

Uso:
  python cf_browser_run.py markdown https://example.com
  python cf_browser_run.py scrape https://example.com h1 a
"""

import argparse
import os
import sys

try:
    import httpx
except ImportError:
    print("Error: instala dependencias con: pip install -r requirements.txt")
    sys.exit(1)

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    # python-dotenv es opcional; las variables pueden venir del entorno.
    pass

API_BASE = (
    "https://api.cloudflare.com/client/v4/accounts/{account_id}/browser-rendering"
)


def get_creds():
    account_id = os.environ.get("CF_ACCOUNT_ID")
    token = os.environ.get("CF_API_TOKEN")
    if not account_id or not token:
        print("Error: define CF_ACCOUNT_ID y CF_API_TOKEN (ver .env.example)")
        sys.exit(1)
    return account_id, token


def post(account_id, token, endpoint, payload):
    url = API_BASE.format(account_id=account_id) + "/" + endpoint
    headers = {
        "Authorization": "Bearer " + token,
        "Content-Type": "application/json",
    }
    resp = httpx.post(url, headers=headers, json=payload, timeout=60.0)
    resp.raise_for_status()
    data = resp.json()
    if not data.get("success"):
        print("Error de la API:", data.get("errors"))
        sys.exit(1)
    return data["result"]


def cmd_markdown(args):
    account_id, token = get_creds()
    # El endpoint /markdown renderiza la pagina (ejecuta JS) y devuelve Markdown.
    result = post(account_id, token, "markdown", {"url": args.url})
    print(result)


def cmd_scrape(args):
    account_id, token = get_creds()
    # Cada selector CSS devuelve sus coincidencias con text/html/attributes.
    elements = [{"selector": s} for s in args.selectors]
    result = post(
        account_id, token, "scrape", {"url": args.url, "elements": elements}
    )
    for block in result:
        selector = block.get("selector")
        for item in block.get("results", []):
            text = (item.get("text") or "").strip()
            print("[" + str(selector) + "] " + text)


def main():
    parser = argparse.ArgumentParser(
        description="Demo de la API REST de Cloudflare Browser Rendering."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_md = sub.add_parser(
        "markdown", help="Convierte una pagina (renderizada con JS) a Markdown"
    )
    p_md.add_argument("url")
    p_md.set_defaults(func=cmd_markdown)

    p_sc = sub.add_parser("scrape", help="Extrae elementos por selector CSS")
    p_sc.add_argument("url")
    p_sc.add_argument("selectors", nargs="+", help="Uno o mas selectores CSS")
    p_sc.set_defaults(func=cmd_scrape)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
