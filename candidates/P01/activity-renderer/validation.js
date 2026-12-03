// Validation for the supported AD subset; never evaluate guard expressions.
const object=v=>v!==null&&typeof v==='object'&&!Array.isArray(v);
const fail=m=>{throw new Error(m)};
export function validate(tree,meta){
 if(!object(meta))fail('JSON 必須是物件，例如 {"interactions": {}}');
 const defs=meta.interactions??{};if(!object(defs))fail('interactions 必須是 JSON 物件');
 const used=new Set(),warnings=[];
 if(meta.exceptionValues!==undefined){if(!object(meta.exceptionValues))fail('exceptionValues 必須是 JSON 物件');for(const [name,value] of Object.entries(meta.exceptionValues)){if(!name.trim()||typeof value!=='string'||!value.trim()||value.length>55)fail('exceptionValues 必須是 1–55 字元的非空值表達式');}}

 for(const [id,d] of Object.entries(defs)){
  if(typeof d==='string'){if(!d.trim())fail(id+' 的名稱不可空白');continue;}
  if(!object(d))fail(id+' 的定義必須是文字或物件');
  if(d.label!==undefined&&(typeof d.label!=='string'||!d.label.trim()))fail(id+' 的 label 必須是非空文字');
  if(d.type!==undefined&&!['action','accept','send','call','object','buffer','datastore'].includes(d.type))fail(id+' 的 type 不支援：'+d.type+'（傳送訊號請使用 send）');
  if(d.lane!==undefined&&typeof d.lane!=='string')fail(id+' 的 lane 必須是文字');
  for(const k of ['inputs','outputs'])if(d[k]!==undefined){if(!Array.isArray(d[k]))fail(id+' 的 '+k+' 必須是陣列');const names=d[k].map(p=>typeof p==='string'?p:p?.label);if(names.some(p=>typeof p!=='string'||!p.trim())||new Set(names).size!==names.length)fail(id+' 的 '+k+' 含空白或重複 Pin 名稱');}
 }
 for(const k of ['objects','objectFlows','removeControlFlows','routes','regionMembers','lanes'])if(meta[k]!==undefined&&!Array.isArray(meta[k]))fail(k+' 必須是陣列');
 if(meta.positions!==undefined){if(!object(meta.positions))fail('positions 必須是物件');for(const [id,p] of Object.entries(meta.positions)){if(!object(p)||!Number.isFinite(p.x)||!Number.isFinite(p.y)||p.x<0||p.y<0)fail(id+' 座標必須是非負有限數字');for(const k of ['w','h'])if(p[k]!==undefined&&(!Number.isFinite(p[k])||p[k]<=0))fail(id+' 尺寸必須大於 0');}}
 for(const r of meta.routes||[])if(!object(r)||!Array.isArray(r.points)||r.points.length<2||r.points.some(p=>!Array.isArray(p)||p.length!==2||!p.every(Number.isFinite)))fail('routes 必須包含至少兩個有效座標');
 let count=0;function visit(t,depth=0){if(++count>1500||depth>120)fail('語法過於複雜，請拆成較小活動');if(t.kind==='action')used.add(t.value);if(t.kind==='raise'&&!Object.hasOwn(meta.exceptionValues||{},t.value))warnings.push('例外 '+t.value+' 使用符號化 ValuePin；可用 exceptionValues 指定實際例外物件表達式');if(t.kind==='alt'&&t.guards.length&& (t.guards.length!==2||t.guards.some(g=>!g.trim())))fail('alt 的條件必須為兩個非空條件，例如 [approved,rejected]');if(t.kind==='loop'&&t.bounds&&!/^(?:\d+,)?(?:\d+|\*)$/.test(t.bounds))fail('loop 次數格式錯誤，例如 loop(1,3)');if(t.kind==='group')for(const a of t.attributes)for(const h of a.handlers||[]){if(a.kind!=='catch')used.add(h.event);visit(h.body,depth+1)}if(t.next)visit(t.next,depth+1);if(t.body)visit(t.body,depth+1);for(const c of t.items||[])visit(c,depth+1);}
 visit(tree);const missing=[...used].filter(id=>!Object.hasOwn(defs,id)&&!Object.hasOwn(meta,id));const unused=Object.keys(defs).filter(id=>!used.has(id));if(missing.length)warnings.push('未定義的動作將顯示 ID：'+missing.join(', '));if(unused.length)warnings.push('未使用的 Interaction Definitions：'+unused.join(', '));return warnings;
}
export function checkGraph(g){const ids=new Set(g.nodes.map(n=>n.id));for(const e of g.edges)if(!ids.has(e.from)||!ids.has(e.to))fail('連線指向不存在的節點');for(const n of g.nodes){if(n.type==='exceptionGroup'){checkGraph(n.protectedPart.graph);for(const h of n.handlers)checkGraph(h.graph);}const i=g.edges.filter(e=>e.to===n.id).length,o=g.edges.filter(e=>e.from===n.id).length;const ok=({initial:i===0,activityFinal:o===0,flowFinal:o===0,raise:o===0,decision:i===1&&o>=2,merge:i>=2&&o===1,fork:i===1&&o>=2,join:i>=1&&o===1})[n.type];if(ok===false)fail('UML 節點連線數量不正確：'+n.type+' ('+i+' 入 / '+o+' 出)');}return g;}
export function prepareMetadata(meta,example,source){const warnings=[];if(example&&object(meta)&&source.trim()!==example.source.trim()){for(const k of ['positions','routes','regionMembers','objects','objectFlows','removeControlFlows'])if(meta[k]!==undefined&&JSON.stringify(meta[k])===JSON.stringify(example.metadata[k])){delete meta[k];warnings.push('已忽略舊範例專用設定：'+k);}}return warnings;}

// Reject overlapping nodes and invalid containment before displaying SVG.
export function checkGeometry(g){
 const overlap=(a,b)=>Math.abs(a.x-b.x)<(a.w+b.w)/2-0.1&&Math.abs(a.y-b.y)<(a.h+b.h)/2-0.1;
 for(const [i,a] of g.nodes.entries()){
  if(a.type==='exceptionGroup'){checkGeometry(a.protectedView);for(const h of a.handlerViews)checkGeometry(h.view);}
  if(![a.x,a.y,a.w,a.h].every(Number.isFinite)||a.x-a.w/2<0||a.y-a.h/2<0||a.x+a.w/2>g.width||a.y+a.h/2>g.height)fail('繪圖驗證：節點超出畫布 '+(a.label||a.id));
  for(const b of g.nodes.slice(i+1))if(overlap(a,b))fail('繪圖驗證：節點重疊 '+(a.label||a.id)+' / '+(b.label||b.id));
 }
 for(const e of g.edges)for(const [x,y] of e.points||[])if(!Number.isFinite(x)||!Number.isFinite(y)||x<0||y<0||x>g.width||y>g.height)fail('繪圖驗證：連線超出畫布 '+e.from+' → '+e.to);
 for(const r of g.regions){if(!r.bounds)continue;const {x,y,w,h}=r.bounds;const inside=n=>n.x-n.w/2>=x&&n.x+n.w/2<=x+w&&n.y-n.h/2>=y&&n.y+n.h/2<=y+h;
  for(const n of g.nodes.filter(n=>r.nodes.includes(n.id)))if(!inside(n))fail('繪圖驗證：區域成員超出邊界');
  for(const e of g.edges.filter(e=>e.type==='interrupt'&&r.nodes.includes(e.from)))if(inside(g.nodes.find(n=>n.id===e.to)))fail('繪圖驗證：中斷處理必須位於區域外');
 }
 return g;
}
