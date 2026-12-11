"""Resumen compacto de la UI de Gemini web (botones, campos, menús) para fijar selectores.
Se conecta al Edge abierto con --remote-debugging-port. No escribe nada en la página.
Uso: python -I inspeccionar.py [--puerto 9333]"""
import argparse, json, sys
from playwright.sync_api import sync_playwright

JS = r"""() => {
  const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const out = [];
  for (const e of document.querySelectorAll('button,[role=button],textarea,[contenteditable=true],input,[role=menuitem],[role=option],a[download]')) {
    if (!vis(e)) continue;
    const t = (e.getAttribute('aria-label') || e.innerText || e.placeholder || '').trim().replace(/\s+/g,' ').slice(0,60);
    out.push([e.tagName.toLowerCase(), e.getAttribute('role')||'', t, e.getAttribute('data-test-id')||'', e.className && typeof e.className==='string' ? e.className.split(' ').slice(0,2).join('.') : '']);
  }
  return out;
}"""

ap = argparse.ArgumentParser(); ap.add_argument("--puerto", default="9333"); a = ap.parse_args()
sys.stdout.reconfigure(encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp(f"http://127.0.0.1:{a.puerto}")
    pg = next((pg for c in b.contexts for pg in c.pages if "gemini.google.com" in pg.url), None)
    if not pg: sys.exit("No hay pestaña de gemini.google.com abierta.")
    print("URL:", pg.url.split("?")[0]); print("TITULO:", pg.title())
    for row in pg.evaluate(JS): print(" | ".join(row))
