from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome')
 p=b.new_page(viewport={'width':2000,'height':1600})
 for v,ids in [('6813f9f',[13,17,18,19,20,23,24,25,26,27,30]),('f748279',[13,17])]:
  for i in ids:
   f=Path(__file__).parent/v/f'{i}.svg'
   p.set_content(f.read_text(encoding='utf8'))
   p.locator('svg').screenshot(path=f.with_suffix('.png'))
