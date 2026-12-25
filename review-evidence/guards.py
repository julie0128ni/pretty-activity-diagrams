from pathlib import Path
import json
from playwright.sync_api import sync_playwright
d=Path(__file__).parent
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome')
 p=b.new_page(viewport={'width':1800,'height':1400})
 for v in ('baseline','trial'):
  a=json.loads((d/v/'audit.json').read_text(encoding='utf8'))
  print(v,len(a),[i+1 for i,r in enumerate(a) if r.get('overlaps')],[i+1 for i,r in enumerate(a) if 'error' in r])
  for i in [13,17]:
   f=d/v/f'{i}.svg'
   p.set_content(f.read_text(encoding='utf8'))
   p.locator('svg').screenshot(path=f.with_suffix('.png'))
   p.screenshot(path=d/v/f'crop{i}.png',clip=dict(x=214,y=365 if i==13 else 515,width=334,height=222))
 print('changed SVGs',[f.name for f in (d/'trial').glob('*.svg') if f.read_bytes()!=(d/'baseline'/f.name).read_bytes()])
 print('baseline drift',[f.name for f in (d/'baseline').glob('*.svg') if f.read_bytes()!=(d/'f748279'/f.name).read_bytes()])
