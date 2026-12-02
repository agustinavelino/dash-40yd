#!/usr/bin/env python3
"""Convierte guia_e1.html en guia_e1.pdf con el Chromium de Playwright.
Uso: .venv/bin/python experimentos/e1_riel_3v3/a_pdf.py"""
import pathlib
from playwright.sync_api import sync_playwright

aqui = pathlib.Path(__file__).resolve().parent
with sync_playwright() as p:
    nav = p.chromium.launch()
    pg = nav.new_page()
    pg.goto((aqui / "guia_e1.html").as_uri())
    pg.pdf(path=str(aqui / "guia_e1.pdf"), format="A4", print_background=True, prefer_css_page_size=True,
           display_header_footer=True, header_template="<span></span>",
           footer_template='<div style="font-size:8pt;width:100%;text-align:center;color:#777">'
                           'DASH · E1 riel de 3.3 V · guía de banco · <span class="pageNumber"></span> / <span class="totalPages"></span></div>')
    nav.close()
print("ok", aqui / "guia_e1.pdf")
