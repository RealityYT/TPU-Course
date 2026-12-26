#!/usr/bin/env python3
"""Build slide PDFs and speaker notes from a slide source folder.

    python3 tools/build_slides.py week-01/slides-src week-01/slides.pdf week-01/slides-notes.md

A source folder holds deck.json (title, slide order, font links), deck.css and
slides/<id>.html, one <section> per slide drawn on a 1920x1080 page.
Speaker notes are the <aside> inside each slide.
Needs: pip install playwright && playwright install chromium
"""
import html, json, math, os, pathlib, re, sys
from playwright.sync_api import sync_playwright

BASE = """*{box-sizing:border-box} html,body{margin:0;padding:0}
h1,h2,h3,p{margin:0} body{-webkit-print-color-adjust:exact;print-color-adjust:exact}
@page{size:1920px 1080px;margin:0}
section{position:relative;width:1920px;height:1080px;overflow:hidden;break-after:page}
section:last-of-type{break-after:auto} aside{display:none}
x-connector{display:none} svg.wires{position:absolute;left:0;top:0;pointer-events:none}
"""

def connector(m):
    attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(0)))
    x1, y1, x2, y2 = (float(attrs[k]) for k in ("x1", "y1", "x2", "y2"))
    style = attrs.get("style", "")
    color = re.search(r"color:\s*([^;]+)", style)
    color = color.group(1) if color else "currentColor"
    width = re.search(r"border-width:\s*([\d.]+)", style)
    width = float(width.group(1)) if width else 2
    out = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"/>'
    if attrs.get("head") != "none":
        a, size = math.atan2(y2 - y1, x2 - x1), width * 3.5
        pts = [(x2, y2)] + [(x2 - size * math.cos(a + d), y2 - size * math.sin(a + d)) for d in (0.5, -0.5)]
        out += f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{color}"/>'
    return out

def slide(source):
    wires = [connector(m) for m in re.finditer(r"<x-connector\b[^>]*>", source)]
    if wires:
        svg = f'<svg class="wires" width="1920" height="1080">{"".join(wires)}</svg>'
        source = source.replace("</section>", svg + "</section>")
    return source

def notes(title, slides):
    out = [f"# {title}: speaker notes", ""]
    for n, source in enumerate(slides, 1):
        head = re.search(r"<h[12][^>]*>(.*?)</h[12]>", source, re.S)
        head = re.sub(r"<[^>]+>", " ", head.group(1)) if head else "(section break)"
        out.append(f"## {n}. {html.unescape(' '.join(head.split()))}")
        for aside in re.findall(r"<aside>(.*?)</aside>", source, re.S):
            out += [""] + [html.unescape(line) + "\n" for line in aside.strip().split("\n")]
        out.append("")
    return "\n".join(out)

def main(src, pdf, notes_path):
    src, pdf = pathlib.Path(src).resolve(), pathlib.Path(pdf).resolve()
    deck = json.loads((src / "deck.json").read_text())
    slides = [(src / "slides" / f"{i}.html").read_text() for i in deck["order"]]
    links = "".join(f'<link rel="stylesheet" href="{u}">' for u in deck["fonts"])
    page_html = (f'<!doctype html><meta charset="utf-8"><title>{deck["title"]}</title>{links}'
                 f"<style>{BASE}{(src / 'deck.css').read_text()}</style>"
                 + "".join(slide(s) for s in slides))
    tmp = src / "slides" / "_all.html"
    tmp.write_text(page_html)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM") or None)
            page = browser.new_page(viewport={"width": 1920, "height": 1080})
            page.goto(tmp.as_uri(), wait_until="networkidle")
            page.emulate_media(media="print")
            page.evaluate("document.fonts.ready")
            # Report anything that runs off a slide or a box, so layout faults are caught.
            faults = page.evaluate("""() => {
              const out = [];
              for (const s of document.querySelectorAll('section')) {
                const S = s.getBoundingClientRect();
                for (const e of s.querySelectorAll('p,h1,h2,h3,table,pre,ul,ol')) {
                  const r = e.getBoundingClientRect();
                  if (r.width && (r.right > S.right + 1 || r.bottom > S.bottom + 1 || (!e.closest('.foot,.fig') && !e.matches('.foot,.t,.box') && !e.closest('.t') && r.bottom > S.top + 1000)))
                    out.push(s.id + ': off slide: ' + e.textContent.slice(0, 40));
                  else if (e.matches('p.box,pre') && (e.scrollWidth > e.clientWidth + 2 || e.scrollHeight > e.clientHeight + 2))
                    out.push(s.id + ': overflows its box: ' + e.textContent.slice(0, 40));
                }
              }
              const fonts = [...document.fonts].filter(f => f.status === 'loaded').length;
              return {out, fonts};
            }""")
            page.pdf(path=str(pdf), prefer_css_page_size=True, print_background=True)
            browser.close()
    finally:
        tmp.unlink()
    pathlib.Path(notes_path).write_text(notes(deck["title"], slides))
    for fault in faults["out"]:
        print("  layout:", fault)
    print(f"{pdf.name}: {len(slides)} slides, {faults['fonts']} web fonts loaded")

if __name__ == "__main__":
    main(*sys.argv[1:4])
