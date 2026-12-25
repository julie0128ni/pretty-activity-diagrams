from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,subprocess,time,json,urllib.request
out=Path(__file__).resolve().parent
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome')
 for version in ['f748279','trial']:
  p=b.new_page()
  server=None
  try:
   if version=='personal':
    p.goto((out.parent/'final-app/index.html').as_uri())
   else:
    server=subprocess.Popen(['node','node_modules/vite/bin/vite.js','--host','127.0.0.1','--port','5197','--strictPort'],cwd=Path(sys.argv[1])/version,stdout=subprocess.DEVNULL)
    for _ in range(50):
     try: urllib.request.urlopen('http://127.0.0.1:5197/');break
     except OSError: time.sleep(.2)
    p.goto('http://127.0.0.1:5197/')
    p.evaluate("async()=>await (await import('/src/activity/loadActivityEngine.ts')).loadActivityEngine()")
   p.evaluate("document.head.innerHTML='';document.body.innerHTML=''")
   rows=p.evaluate("""()=>PrettyAD.examples.map(({name,pa,context,category})=>{
    try{
     let m,svg
     if(window.ActivityUML){
      const doc=ActivityModel.prepare(ActivityUML.fromProcessAlgebra(pa,context,'structured')).doc
      m=ActivityModel.toDrawing(doc)
      svg=ActivityUML.exportSVG(m,name)
     }else ({model:m,svg}=PrettyAD.renderFromProcessAlgebra(pa,context))
     document.body.innerHTML=svg
     const ts=[...document.querySelectorAll('text')], overlaps=[]
     ts.forEach((t,i)=>ts.slice(i+1).forEach(u=>{
       let a=t.getBoundingClientRect(),b=u.getBoundingClientRect()
       if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>1 && Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1) overlaps.push([t.textContent,u.textContent])
     }))
     return {name,pa,category,svg,m,overlaps,text:ts.map(t=>t.textContent)}
    }catch(e){return {name,pa,category,error:e.message}}
   })""")
   folder=out/('baseline' if version=='f748279' else version)
   folder.mkdir(exist_ok=True)
   for i,r in enumerate(rows,1):
    if 'svg' in r: (folder/f'{i}.svg').write_text(r.pop('svg'),encoding='utf8')
    if version=='6813f9f' or r.get('overlaps') or 'error' in r and not r['category'].startswith('Invalid'): print(version,i,r['name'],r.get('overlaps'),r.get('error',''))
   (folder/'audit.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf8')
  finally:
   p.close()
   if server: server.terminate();server.wait()
