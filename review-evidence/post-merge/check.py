from pathlib import Path
import json,re,xml.etree.ElementTree as ET
root=Path.cwd()
spec=(Path(__file__).resolve().parents[2]/'assignment.md').read_text(encoding='utf8').split('# Appendix 2')[1]
cases=re.findall(r'\x60{3}text(.*?)\x60{3}',spec,re.S)
for v in ['post/structured','post/smart']:
 d=root/v
 rows=json.loads((d/'audit.json').read_text(encoding='utf8'))
 assert len(rows)==34 and all(('error' in r)==(i>=30) for i,r in enumerate(rows))
 for pa,i in zip(cases,[1,3,4,7,8,9,12,25,24,26,22,28,10,31],strict=True):
  assert pa.split()==rows[i-1]['pa'].split()
 print(v,'30 valid, 4 rejected, 14 appendix inputs matched')
 for i,r in enumerate(rows[:30],1):
  assert not (r['hits'] or r['bounds'] or r['overlaps'])
  tree=ET.parse(d/f'{i}.svg')
  m=r['m']
  if r['overlaps'] or any('…' in t for t in r['text']): print('inspect',i,r['overlaps'] or 'ellipsis')
  if i in [19,20]:
   rect={q.get('data-pin'):q for q in tree.iter() if q.get('data-pin')}
   edges=[e for e in m['edges'] if e['kind']=='object']
   assert len(edges)==len(rect)==(2 if i==19 else 4)
   for n in m['nodes']:
    for pin in n.get('pins',[]):
     box=rect[pin['id']]
     x,y,w,h=[float(box.get(k)) for k in ['x','y','width','height']]
     assert w==h==10 and pin['name']+' : '+pin['type'] in r['text']
     assert min(abs(abs(x+5-n['x'])-n['w']/2-5),abs(abs(y+5-n['y'])-n['h']/2-5))<.02
     src=pin['dir']=='out'
     matches=[]
     for e in edges:
      if e['source' if src else 'target']!=n['id']: continue
      px,py=e['points'][0 if src else -1]
      if abs(max(abs(px-x-5),abs(py-y-5))-5)<.02: matches.append(e)
     assert len(matches)==1
     obj=next(o for o in m['nodes'] if o['id']==matches[0]['target' if src else 'source'])
     assert obj['label']==pin['name']
     print(i,n['label'],pin['dir'],pin['name'],matches[0]['id'])
  if i==23: assert {'accept','send','call','acceptTime'}<={n['kind'] for n in m['nodes']}
  if i==25: assert any(e['kind']=='interrupt' for e in m['edges'])
  if i in (26,27): assert {e['label'] for e in m['edges'] if e['kind']=='exception'}==({'PaymentError'} if i==26 else {'Timeout','DataError'})
  if i==30:
   assert len(m['notes'])==2
   for note in m['notes']:
    assert note['text'] in ' '.join(r['text'])
    print(i,note['attachTo'],note['text'])
 print('Focused assertions passed')
