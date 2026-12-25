import json
from pathlib import Path
base=Path(__file__).parent
vs=['570edd5','personal','6813f9f','3a55fa2','cfeda3d','d49bc5f','f748279']
for v in vs:
 p=base/v
 a=json.loads((p/'audit.json').read_text(encoding='utf8'))
 print(v,'overlaps',[i+1 for i,r in enumerate(a) if r.get('overlaps')],'ellipses',[(i+1,sum('…' in t for t in r['text'])) for i,r in enumerate(a) if any('…' in t for t in r.get('text',[]))],'tint',[i for i in range(1,31) if '#e9eff8' in (p/f'{i}.svg').read_text(encoding='utf8')])
 print('17',a[16]['text'][:5])
 if v in ('cfeda3d','d49bc5f','570edd5'):
  other=base/('personal' if v=='570edd5' else 'f748279')
  print('SVG differences from',other.name,[i for i in range(1,31) if (p/f'{i}.svg').read_bytes()!=(other/f'{i}.svg').read_bytes()])
exec((base/'check.py').read_text(encoding='utf-8-sig').replace("['6813f9f','f748279','personal']","vs"))
