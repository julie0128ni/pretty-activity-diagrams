import sys,json,subprocess,time,urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path.cwd()
step=sys.argv[1]
server=subprocess.Popen(['node','node_modules/vite/bin/vite.js','--host','127.0.0.1','--port','5197','--strictPort'],stdout=subprocess.DEVNULL)
try:
 for _ in range(80):
  try: urllib.request.urlopen('http://127.0.0.1:5197');break
  except OSError: time.sleep(.2)
 assert server.poll() is None
 with sync_playwright() as pw:
  b=pw.chromium.launch(channel='chrome')
  p=b.new_page()
  p.goto('http://127.0.0.1:5197/')
  p.evaluate("async()=>await (await import('/src/activity/loadActivityEngine.ts')).loadActivityEngine()")
  p.evaluate("document.head.innerHTML='';document.body.innerHTML=''")
  for mode in ['structured','smart']:
   folder=root/step/mode
   folder.mkdir(exist_ok=True,parents=True)
   rows=p.evaluate("""mode=>PrettyAD.examples.map(({name,pa,context,category})=>{
    try{
     const doc=ActivityModel.prepare(ActivityUML.fromProcessAlgebra(pa,context,mode)).doc
     const m=ActivityModel.toDrawing(doc),svg=ActivityUML.exportSVG(m,name)
     document.body.innerHTML=svg
     const ts=[...document.querySelectorAll('text')], overlaps=[], hits=[],bounds=[]
     const v=document.querySelector('svg').viewBox.baseVal
     for(const [i,t] of ts.entries()){
       const a=t.getBBox()
       for(const u of ts.slice(i+1)){
        const b=u.getBBox()
        if(Math.min(a.x+a.width,b.x+b.width)>Math.max(a.x,b.x)+1 && Math.min(a.y+a.height,b.y+b.height)>Math.max(a.y,b.y)+1)overlaps.push([t.textContent,u.textContent])
       }
       if(!['[','{'].includes(t.textContent[0]))continue
       if(a.x<v.x||a.y<v.y||a.x+a.width>v.x+v.width||a.y+a.height>v.y+v.height)bounds.push(t.textContent)
       for(const e of document.querySelectorAll('path[data-edge]')){
        const len=e.getTotalLength()
        for(let k=0;k<len;k++){
         const q=e.getPointAtLength(k)
         if(q.x>a.x-2&&q.x<a.x+a.width+2&&q.y>a.y-2&&q.y<a.y+a.height+2){hits.push([t.textContent,e.getAttribute('data-edge')]);break}
        }
       }
     }
     return {name,pa,category,svg,m,hits,bounds,overlaps,text:ts.map(t=>t.textContent)}
    }catch(e){return {name,pa,category,error:e.message}}
   })""",mode)
   assert len(rows)==34
   prev={'P0':'base','P1':'P0','P2':'P1','P3':'P2'}.get(step)
   if prev:
    before=root/prev/mode
    old=json.loads((before/'audit.json').read_text(encoding='utf8'))
   changes=[]
   for n,row in enumerate(rows,1):
    assert ('error' in row)==(n>30),row.get('error')
    if n>30:
     if prev: assert row==old[n-1]
     continue
    svg=row.pop('svg')
    (folder/f'{n}.svg').write_text(svg,encoding='utf8')
    if prev:
     r=old[n-1]
     assert row['text']==r['text']
     assert row['m']['nodes']==r['m']['nodes'],(n,'nodes')
     def edges(m):return [{k:v for k,v in e.items() if k!='points'} for e in m['edges']]
     assert edges(row['m'])==edges(r['m'])
     if step!='P1':assert row['m']==r['m']
     if svg!=(before/f'{n}.svg').read_text(encoding='utf8'):changes.append(n)
    if not prev or n in changes or n in [5,13,17,18,29]:
     p.set_content(svg)
     p.locator('svg').screenshot(path=folder/f'{n}.png')
    if any(row[k] for k in ['hits','bounds','overlaps']):print(mode,n,row['hits'],row['bounds'],row['overlaps'])
   (folder/'audit.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf8')
   print(mode,'30 SVG, 4 rejected, changes:',changes,flush=True)
   if prev:
    assert not any(row.get('overlaps') or row.get('bounds') for row in rows)
    if step!='P0':assert not any(row.get('hits') for row in rows)
  b.close()
finally:
 server.terminate();server.wait()
