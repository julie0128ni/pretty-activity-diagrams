"""Run from the repository root with Python Playwright and Chrome."""
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    page = browser.new_page()
    page.goto(Path("final-app/index.html").resolve().as_uri())
    rows = page.evaluate("""() => PrettyAD.examples
        .filter(e => !e.category.startsWith('Invalid'))
        .map(e => PrettyAD.renderFromProcessAlgebra(e.pa, e.context).svg)""")
    assert len(rows) == 30

    def contacts(svg):
        page.set_content(svg)
        return page.evaluate("""() => {
          const hits = [];
          for (const t of document.querySelectorAll('text')) {
            if (!['[','{'].includes(t.textContent[0])) continue;
            const a = t.getBBox();
            for (const e of document.querySelectorAll('path[data-edge]')) {
              const length = e.getTotalLength();
              for (let k = 0; k < length; k++) {
                const q = e.getPointAtLength(k);
                if (q.x > a.x-2 && q.x < a.x+a.width+2 &&
                    q.y > a.y-2 && q.y < a.y+a.height+2) {
                  hits.push(t.textContent);
                  break;
                }
              }
            }
          }
          return hits;
        }""")

    changed, before, after = [], {}, {}
    for i, svg in enumerate(rows, 1):
        old = Path(f"review-evidence/personal/{i}.svg").read_text(encoding="utf8")
        if old != svg:
            changed.append(i)
        for data, result in [(old, before), (svg, after)]:
            hits = contacts(data)
            if hits:
                result[i] = hits
    browser.close()
    print("30 valid SVGs compared. Changed:", changed)
    print("Guard and constraint contacts before:", before, "after:", after)
    assert changed == [5, 29] and sorted(before) == changed and not after
