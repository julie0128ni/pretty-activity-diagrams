export function build(tree,meta={},fragment=false){
 const nodes=[],edges=[],regions=[],lanes=[],blocks=[];const raised=new Set();let serial=0,mayThrowUnknown=false;
 const node=(type,label='',ctx={},extra={})=>{let n={id:'n'+(++serial),type,label,lane:ctx.lane||'',scope:ctx.scope||'',...extra};nodes.push(n);return n.id};
 const edge=(a,b,label='',type='control',extra={})=>{if(a&&b)edges.push({from:a,to:b,label,type,...extra})};
 const connect=(incoming,b)=>incoming.forEach(a=>typeof a==='object'?edge(a.from,b,a.label,'control',Object.fromEntries(Object.entries(a).filter(([k])=>k!=='from'&&k!=='label'))):edge(a,b));
 const action=(id,ctx,type='action')=>{let d=meta.interactions?.[id]??meta[id]??{};if(typeof d==='string')d={label:d};return node(d.type||type,d.label||id,{...ctx,lane:d.lane||ctx.lane},{inputs:d.inputs||[],outputs:d.outputs||[]})};
 function walk(t,ins,ctx={}){switch(t.kind){
 case 'end': if(t.value==='C'||t.value==='©')return ins;connect(ins,node(ctx.activityFinal?'activityFinal':'flowFinal','',ctx));return [];
 case 'action':{mayThrowUnknown=true;let n=action(t.value,ctx);connect(ins,n);return walk(t.next,[n],ctx)}
 case 'ref':{mayThrowUnknown=true;let n=node('call',t.value,ctx);connect(ins,n);return [n]}
 case 'raise':{raised.add(t.value);let n=node('raise','raise '+t.value,ctx,{exceptionName:t.value,exceptionValue:Object.hasOwn(meta.exceptionValues||{},t.value)?meta.exceptionValues[t.value]:`exception(${JSON.stringify(t.value)})`});connect(ins,n);return []}
 case '>>':return t.items.reduce((a,b)=>{if(!a.length)throw Error('不可達流程：終止節點之後不能繼續執行');return walk(b,a,ctx)},ins);
 case 'join':{let n=node('join',t.cond?'{joinSpec = '+t.cond+'}':'',ctx);connect(ins,n);return [n]}
 case 'alt':case 'par':case 'fork':{
  const alt=t.kind==='alt',n=node(alt?'decision':'fork','',ctx);connect(ins,n);
  const block={id:n,scope:ctx.scope||'',kind:t.kind,branches:[]};blocks.push(block);
  let out=[];t.items.forEach((b,i)=>{const scope=n+'/'+i;block.branches.push(scope);let before=edges.length;let r=walk(b,[n],{...ctx,scope});if(alt&&t.guards?.[i]){let e=edges.slice(before).find(e=>e.from===n);if(e)e.label='['+t.guards[i]+']';else r=r.map(v=>v===n?{from:n,label:'['+t.guards[i]+']'}:v)}out.push(...r)});
  if(t.kind==='fork')return out;if(!out.length)return [];if(out.length===1)return out;
  const j=node(alt?'merge':'join','',ctx);connect(out,j);return [j];}
 case 'loop':{
  const bounded=!!t.bounds;let incoming=ins,count='',min=0,max='*';
  if(bounded){const parts=t.bounds.split(',');min=parts.length===2?Number(parts[0]):0;max=parts.at(-1);if(!Number.isInteger(min)||min<0||!(max==='*'||(/^\d+$/.test(max)&&Number(max)>=min)))throw Error('Invalid loop bounds');count='count'+(serial+1);const init=node('action',count+' := 0',ctx);connect(incoming,init);incoming=[init]}
  const m=node('merge','',ctx);connect(incoming,m);const d=node('decision','',ctx);nodes.find(n=>n.id===m).combinedDecision=d;edge(m,d);
  const scope=m+'/body',block={id:m,scope:ctx.scope||'',kind:'loop',branches:[scope]};blocks.push(block);
  const bodyCtx={...ctx,scope};let before=edges.length;let r=walk(t.body,[d],bodyCtx);
  let guard=t.cond||'true';
  if(bounded){const limit=max==='*'?'':count+' < '+max;const mandatory=min?count+' < '+min:'';
   if(!t.cond||min===Number(max))guard=limit||'true';
   else if(limit&&mandatory)guard=limit+' and ('+mandatory+' or ('+t.cond+'))';
   else if(limit)guard=limit+' and ('+t.cond+')';else if(mandatory)guard=mandatory+' or ('+t.cond+')';
   if(r.length){const inc=node('action',count+' := '+count+' + 1',bodyCtx);connect(r,inc);r=[inc]}}
  const first=edges.slice(before).find(e=>e.from===d);if(first){first.label='['+guard+']';first.loopEnter=m;}
  if(r.length){for(const v of r){const a=typeof v==='object'?v:{from:v};edge(a.from,m,a.label||(!first?'['+guard+']':''),'control',{...a,from:a.from,to:m,backLoop:m});}}
  else {delete nodes.find(n=>n.id===m).combinedDecision; // no normal return: remove redundant merge
   const j=nodes.findIndex(n=>n.id===m);nodes.splice(j,1);for(const e of edges)if(e.to===m)e.to=d;const k=edges.findIndex(e=>e.from===m&&e.to===d);if(k>=0)edges.splice(k,1);block.id=d;for(const e of edges)if(e.loopEnter===m)e.loopEnter=d;}
  return [{from:d,label:'[else]',exitLoop:block.id}];}
 case 'group':{let c={...ctx};let attrs=t.attributes;for(let a of attrs){if(a.kind==='activityFinal')c.activityFinal=true;if(a.kind==='swimlanes'){let names=[...a.value.matchAll(/"((?:\\.|[^"\\])*)"/g)].map(m=>JSON.parse('"'+m[1]+'"'));if(a.value.includes(':'))names.shift();for(let l of names)if(!lanes.includes(l))lanes.push(l)}if(a.kind==='inlane'){let names=[...a.value.matchAll(/"([^" ]+(?: [^"]*)?)"/g)].map(m=>m[1]);c.lane=names.at(-1)||'';if(c.lane&&!lanes.includes(c.lane))lanes.push(c.lane)}if(a.kind==='notinlane'){let excluded=[...a.value.matchAll(/"([^"]+)"/g)].map(m=>m[1]);if(a.value.includes(':'))excluded.shift();c.lane=lanes.find(l=>!excluded.includes(l))||''}}
 const catches=attrs.filter(a=>a.kind==='catch').flatMap(a=>a.handlers);
 if(catches.length){
  if(attrs.some(a=>['interrupt','accept','swimlanes','activityFinal'].includes(a.kind)))throw Error('catch 與 interrupt、accept、swimlanes 或 activityFinal 同層混用尚不支援；請使用獨立巢狀區塊');
  if(new Set(catches.map(h=>h.event)).size!==catches.length||catches.some(h=>!h.event.trim()))throw Error('catch 例外名稱不可重複或空白');
  const submeta={interactions:meta.interactions||{},exceptionValues:meta.exceptionValues||{}};
  const part=body=>{const raw=build(body,submeta,true);return {graph:raw,canComplete:raw.canComplete};};
  const protectedPart=part(t.body),handlers=catches.map(h=>({exception:h.event,...part(h.body)}));
  // The language has names, not a classifier hierarchy. Explicit raises match exact names;
  // ordinary interactions may throw an unspecified exception.
  const possible=handlers.filter(h=>protectedPart.graph.mayThrowUnknown||protectedPart.graph.raised.includes(h.exception));
  for(const name of protectedPart.graph.raised)if(!handlers.some(h=>h.exception===name))raised.add(name);
  mayThrowUnknown ||= protectedPart.graph.mayThrowUnknown;
  for(const h of possible){for(const name of h.graph.raised)raised.add(name);mayThrowUnknown ||= h.graph.mayThrowUnknown;}
  const n=node('exceptionGroup','',c,{protectedPart,handlers});connect(ins,n);
  return protectedPart.canComplete||possible.some(h=>h.canComplete)?[n]:[];
 }
 const interrupts=attrs.filter(a=>a.kind==='interrupt').flatMap(a=>a.handlers);
 if(interrupts.length){
  const id='region'+(serial+1),bodyScope=id+'/body',handlerScopes=interrupts.map((_,i)=>id+'/handler'+i);
  blocks.push({id,scope:c.scope||'',kind:'interrupt',branches:[bodyScope,...handlerScopes]});
  const start=nodes.length;let out=walk(t.body,ins,{...c,scope:bodyScope});
  const region={type:'interrupt',nodes:nodes.slice(start).map(n=>n.id),label:'«interruptible»',entry:ins.map(a=>typeof a==='object'?a.from:a),handlers:[]};regions.push(region);
  for(const [i,h] of interrupts.entries()){
   const hc={...c,scope:handlerScopes[i]},n=action(h.event,hc,'accept');nodes.find(v=>v.id===n).type='accept';region.nodes.push(n);
   const before=edges.length;const result=walk(h.body,[n],hc);const first=edges.slice(before).filter(e=>e.from===n);if(first.length!==1)throw Error('中斷處理必須有單一入口');first[0].type='interrupt';region.handlers.push({event:n,target:first[0].to});out.push(...result);
  }
  if(out.length>1){const m=node('merge','',c);connect(out,m);out=[m];}return out;
 }
 let out=walk(t.body,ins,c);for(const a of attrs.filter(a=>a.kind==='accept'))for(const h of a.handlers){const n=action(h.event,c,'accept');out.push(...walk(h.body,[n],c));}return out}

 default:throw Error('Unsupported AST '+t.kind)}}
 const initial=node('initial');let out=walk(tree,[initial]);const canComplete=out.length>0;if(out.length)connect(out,node(fragment?'flowFinal':'activityFinal','',{}, {implicitCompletion:true}));for(let l of meta.lanes||[])if(!lanes.includes(l))lanes.push(l);for(let n of nodes)if(n.lane&&!lanes.includes(n.lane))lanes.push(n.lane);
 // Explicit presentation metadata for object nodes and object flows.
 for(let o of meta.objects||[]){let id=node(o.type||'object',o.label||o.id,{lane:o.lane});nodes.at(-1).externalId=o.id;if(o.lane&&!lanes.includes(o.lane))lanes.push(o.lane)}
 for(let e of meta.objectFlows||[]){const find=x=>nodes.find(n=>n.id===x||n.externalId===x||n.label===x)?.id;let a=find(e.from),b=find(e.to);if(!a||!b)throw Error('Unknown object flow endpoint');if(e.replaceControl) {const k=edges.findIndex(f=>f.from===a&&f.to===b&&f.type==='control');if(k>=0)edges.splice(k,1)}edge(a,b,e.label||'','object');Object.assign(edges.at(-1),{fromPin:e.fromPin,toPin:e.toPin})}
 for(const pair of meta.removeControlFlows||[]){const k=edges.findIndex(e=>e.type==='control'&&nodes.find(n=>n.id===e.from)?.label===pair[0]&&nodes.find(n=>n.id===e.to)?.label===pair[1]);if(k>=0)edges.splice(k,1)}
 for(const [i,r] of (meta.regionMembers||[]).entries()){if(!regions[i]||r.some(id=>!nodes.some(n=>n.id===id)))throw Error("Invalid region membership");regions[i].nodes=r;}
 for(const r of meta.routes||[]){const e=edges.find(e=>e.from===r.from&&e.to===r.to&&(!r.type||r.type===e.type));if(!e)throw Error('Unknown route '+r.from+' → '+r.to);e.points=r.points;e.labelPosition=r.labelPosition;}
 return {nodes,edges,regions,lanes,blocks,canComplete,raised:[...raised],mayThrowUnknown};
}
// An exception handler is a relationship, not an ordinary ActivityEdge.
// Bundle is a presentation container only; protected/handler bodies are nested graphs.
function prepareException(n){
 const view=part=>{const v=layout(part.graph);const omit=new Set(v.nodes.filter(x=>x.implicitCompletion).map(x=>x.id));
 // Keep a completion marker when a guarded exit would otherwise be invisible.
 for(const e of v.edges)if(omit.has(e.to)&&e.label)omit.delete(e.to);
 const nodes=v.nodes.filter(x=>!omit.has(x.id));const edges=v.edges.filter(e=>!omit.has(e.from)&&!omit.has(e.to));
 if(!nodes.length)throw Error('catch 的受保護或處理流程不可為空');
 const pts=edges.flatMap(e=>e.points||[]),regions=v.regions.map(r=>r.bounds).filter(Boolean);
 const leftOf=x=>x.type==='exceptionGroup'?x.x-x.exceptionLayout.pw/2:x.x-x.w/2;
 const rightOf=x=>x.type==='exceptionGroup'?x.x+x.exceptionLayout.pw/2+x.exceptionLayout.gap+x.exceptionLayout.hw:x.x+x.w/2;
 const l=Math.min(...nodes.map(leftOf),...pts.map(p=>p[0]),...regions.map(r=>r.x))-30;
 const r=Math.max(...nodes.map(rightOf),...pts.map(p=>p[0]),...regions.map(r=>r.x+r.w))+30;
 const t=Math.min(...nodes.map(x=>x.y-x.h/2),...pts.map(p=>p[1]),...regions.map(r=>r.y))-28;
 const b=Math.max(...nodes.map(x=>x.y+x.h/2),...pts.map(p=>p[1]),...regions.map(r=>r.y+r.h))+28;
 return {...v,nodes,edges,crop:[l,t,r-l,b-t],displayW:r-l,displayH:b-t};};
 n.protectedView=view(n.protectedPart);n.handlerViews=n.handlers.map(h=>({...h,view:view(h)}));
 const pw=n.protectedView.displayW+20,ph=n.protectedView.displayH+48;
 const hw=Math.max(...n.handlerViews.map(h=>h.view.displayW+20));
 const gap=Math.max(130,...n.handlers.map(h=>h.exception.length*8+40));
 const stack=n.handlerViews.reduce((a,h)=>a+h.view.displayH+48,0)+30*(n.handlerViews.length-1);
 n.w=pw+2*(gap+hw+20);n.h=Math.max(ph,stack);n.exceptionLayout={pw,hw,gap,stack};
}
// Deliberately simple rank layout; manual coordinates can override it.
function rankLayout(g,positions={}){
 // UML 2.4.1 §12.3.36: one symbol may represent an adjacent merge/decision pair.
 // Preserve the semantic graph; collapse only the presentation copy.
 const pairs=new Map(g.nodes.filter(n=>n.combinedDecision).map(n=>[n.combinedDecision,n.id]));
 g={...g,nodes:g.nodes.filter(n=>!pairs.has(n.id)).map(n=>({...n,type:n.combinedDecision?'mergeDecision':n.type})),edges:g.edges.filter(e=>pairs.get(e.to)!==e.from).map(e=>({...e,from:pairs.get(e.from)||e.from,to:pairs.get(e.to)||e.to})),regions:g.regions.map(r=>({...r,nodes:[...new Set(r.nodes.map(id=>pairs.get(id)||id))],entry:(r.entry||[]).map(id=>pairs.get(id)||id),handlers:(r.handlers||[]).map(h=>({event:pairs.get(h.event)||h.event,target:pairs.get(h.target)||h.target}))}))};
 let ranks=new Map(g.nodes.map(n=>[n.id,0]));for(let n of g.nodes){for(let e of g.edges.filter(e=>e.to===n.id)){if(g.nodes.findIndex(x=>x.id===e.from)<g.nodes.indexOf(n))ranks.set(n.id,Math.max(ranks.get(n.id),ranks.get(e.from)+1))}}let buckets=new Map();for(let n of g.nodes){let r=ranks.get(n.id),l=g.lanes.length?Math.max(0,g.lanes.indexOf(n.lane)):0,k=r+':'+l;let a=buckets.get(k)||[];a.push(n);buckets.set(k,a)}let maxCols=Math.max(1,...[...buckets.values()].map(a=>a.length)),laneW=Math.max(260,maxCols*210+40),width=Math.max(420,laneW*Math.max(1,g.lanes.length));for(let [k,a] of buckets){let [r,l]=k.split(':').map(Number);a.forEach((n,i)=>{let w=['action','call','accept','send','object','buffer','datastore','raise'].includes(n.type)?180:['fork','join'].includes(n.type)?116:['decision','merge','mergeDecision'].includes(n.type)?32:24;let h=w===180?Math.max(58,28+Math.ceil(n.label.length/22)*16):['fork','join'].includes(n.type)?8:w;Object.assign(n,{x:g.lanes.length?l*laneW+laneW/2+(i-(a.length-1)/2)*210:width/2+(i-(a.length-1)/2)*210,y:90+r*120,w,h},positions[n.id]||{})})}for(const n of g.nodes.filter(n=>['fork','join'].includes(n.type)&&!positions[n.id]?.w)){const peers=g.edges.filter(e=>n.type==='fork'?e.from===n.id:e.to===n.id).map(e=>g.nodes.find(p=>p.id===(n.type==='fork'?e.to:e.from)));if(peers.length>1)n.w=Math.max(n.w,2*Math.max(...peers.map(p=>Math.abs(p.x-n.x)))+24)}return {...g,width:Math.max(width,...g.nodes.map(n=>n.x+n.w/2+45)),height:Math.max(220,...g.nodes.map(n=>n.y+n.h/2+70)),laneW}}

// Structured, deterministic layout. Each branch owns a disjoint horizontal scope.
// Loop return and exit edges reserve separate gutters; no sample-specific routes.
export function layout(g,positions={}){
 if(g.nodes.some(n=>n.type==='exceptionGroup')&&(Object.keys(positions||{}).length||g.lanes.length))throw Error('catch 暫不支援與手動座標或泳道混用');
 if(Object.keys(positions||{}).length||g.lanes.length)return rankLayout(g,positions||{});
 const pairs=new Map(g.nodes.filter(n=>n.combinedDecision).map(n=>[n.combinedDecision,n.id]));
 const nodes=g.nodes.filter(n=>!pairs.has(n.id)).map(n=>({...n,type:n.combinedDecision?'mergeDecision':n.type}));
 const edges=g.edges.filter(e=>pairs.get(e.to)!==e.from).map(e=>({...e,from:pairs.get(e.from)||e.from,to:pairs.get(e.to)||e.to}));
 const regions=g.regions.map(r=>({...r,nodes:[...new Set(r.nodes.map(id=>pairs.get(id)||id))],entry:(r.entry||[]).map(id=>pairs.get(id)||id),handlers:(r.handlers||[]).map(h=>({event:pairs.get(h.event)||h.event,target:pairs.get(h.target)||h.target}))}));
 const blocks=g.blocks||[],byId=new Map(nodes.map(n=>[n.id,n])),scopeBox=new Map(),blockBox=new Map();
 const actionTypes=['action','call','accept','send','object','buffer','datastore','raise'];
 for(const n of nodes){if(n.type==='exceptionGroup'){prepareException(n);continue;}n.w=actionTypes.includes(n.type)?Math.max(180,Math.min(300,Math.max(0,...n.label.split(/\s+/).map(w=>w.length))*8+32)):['fork','join'].includes(n.type)?116:['decision','merge','mergeDecision'].includes(n.type)?32:24;n.h=actionTypes.includes(n.type)?Math.max(58,28+Math.ceil(n.label.length/Math.max(12,(n.w-20)/7))*16):['fork','join'].includes(n.type)?8:n.w;if(n.type==='raise'){n.w=Math.max(n.w,220);n.h=Math.max(n.h,44+Math.ceil(('Raise '+n.exceptionName).length/Math.floor((n.w-20)/7))*16);n.w=Math.max(n.w,Math.min(460,n.exceptionValue.length*7+35));}}
 const gap=72,localBlocks=s=>blocks.filter(b=>b.scope===s),widths=new Map();
 function measure(s){if(widths.has(s))return widths.get(s);let w=Math.max(240,...nodes.filter(n=>n.scope===s).map(n=>n.w+60));for(const b of localBlocks(s)){const sizes=b.branches.map(measure);const guardWidth=Math.max(0,...edges.filter(e=>e.from===b.id).map(e=>e.label.length*6));const bw=b.kind==='loop'?Math.max(sizes[0]+220,2*(Math.min(35,Math.ceil(guardWidth/6))*7+38)):sizes.reduce((a,c)=>a+c,0)+gap*(sizes.length-1);w=Math.max(w,bw)}widths.set(s,w);return w;}
 function place(s,left){const w=measure(s),cx=left+w/2;scopeBox.set(s,{left,right:left+w,cx});for(const n of nodes.filter(n=>n.scope===s))n.x=cx;for(const b of localBlocks(s)){const sizes=b.branches.map(measure),total=b.kind==='loop'?sizes[0]:sizes.reduce((a,c)=>a+c,0)+gap*(sizes.length-1);let x=cx-total/2;blockBox.set(b.id,{left:b.kind==='loop'?left:x,right:b.kind==='loop'?left+w:x+total,cx,bodyScope:b.branches[0]});b.branches.forEach((child,i)=>{place(child,x);x+=sizes[i]+gap})}}
 const rootWidth=measure('');place('',50);
 // Rank DAG using real forward edges and ordering constraints for loop exits.
 const rank=new Map(nodes.map(n=>[n.id,0]));const constraints=edges.filter(e=>!e.backLoop&&e.from!==e.to).map(e=>[e.from,e.to]);
 for(const r of regions){for(const h of r.handlers||[]){for(const id of r.entry||[])constraints.push([id,h.event]);for(const id of r.nodes)if(id!==h.target)constraints.push([id,h.target]);}}
 function descendant(s,base){if(s===base)return true;let b=blocks.find(b=>b.branches.includes(s));return !!b&&descendant(b.scope,base)}
 for(const e of edges.filter(e=>e.exitLoop&&!e.backLoop)){const b=blocks.find(b=>b.id===e.exitLoop);if(b)for(const n of nodes.filter(n=>descendant(n.scope,b.branches[0])))if(n.id!==e.to)constraints.push([n.id,e.to]);}
 for(let pass=0;pass<nodes.length;pass++){let changed=false;for(const [a,b] of constraints){if(rank.get(b)<rank.get(a)+1){rank.set(b,rank.get(a)+1);changed=true}}if(!changed)break;if(pass===nodes.length-1)throw Error('Cannot lay out cyclic forward graph');}
 // Variable row heights leave enough room for multiline action labels.
 let y=75;const maxRank=Math.max(0,...rank.values());for(let r=0;r<=maxRank;r++){const row=nodes.filter(n=>rank.get(n.id)===r);const h=Math.max(24,...row.map(n=>n.h));for(const n of row)n.y=y+h/2;y+=h+78;}
 // A synchronization bar spans its own immediate branch anchors only.
 for(const n of nodes.filter(n=>['fork','join'].includes(n.type))){const peers=edges.filter(e=>n.type==='fork'?e.from===n.id:e.to===n.id).map(e=>byId.get(n.type==='fork'?e.to:e.from));if(peers.length>1){const lo=Math.min(...peers.map(p=>p.x)),hi=Math.max(...peers.map(p=>p.x));n.x=(lo+hi)/2;n.w=Math.max(116,hi-lo+28)}}
 // Route loop exit around the right of its body and return around the left.
 for(const e of edges){const a=byId.get(e.from),b=byId.get(e.to);if(e.points)continue;
  if(e.backLoop){const box=blockBox.get(e.backLoop);if(!box)continue;const left=box.left+18;const startY=a.y+a.h/2;let bottom=startY+26;let points=[[a.x,startY],[a.x,bottom],[left,bottom],[left,b.y],[b.x-b.w/2,b.y]];
   if(a.id===b.id){points=[[a.x,a.y+a.h/2],[a.x,a.y+55],[left,a.y+55],[left,b.y],[b.x-b.w/2,b.y]];e.labelPosition=[(left+a.x)/2,a.y+48];}
   if(e.exitLoop&&a.id!==b.id){const inner=blockBox.get(e.exitLoop);const body=blocks.find(v=>v.id===e.exitLoop);const members=nodes.filter(n=>body&&descendant(n.scope,body.branches[0]));bottom=Math.max(startY,...members.map(n=>n.y+n.h/2))+42;const right=inner.right-18;points=[[a.x+a.w/2,a.y],[right,a.y],[right,bottom],[left,bottom],[left,b.y],[b.x-b.w/2,b.y]];e.labelPosition=[(a.x+a.w/2+right)/2,a.y-10];}
   e.points=points;
  }else if(e.exitLoop){const box=blockBox.get(e.exitLoop);if(!box)continue;const right=box.right-18;const endY=b.y-b.h/2;let bend=endY-25;const endX=b.type==='join'?Math.max(b.x-b.w/2+5,Math.min(b.x+b.w/2-5,a.x)):b.x;if(b.type==='merge'&&Math.abs(a.x-b.x)>1){const port=b.x+Math.sign(a.x-b.x)*b.w/2;const approach=a.x<b.x?Math.min(right,port-18):Math.max(right,port+18);e.points=[[a.x+a.w/2,a.y],[right,a.y],[right,bend],[approach,bend],[approach,b.y],[port,b.y]];}else e.points=[[a.x+a.w/2,a.y],[right,a.y],[right,bend],[endX,bend],[endX,endY]];e.labelPosition=[(a.x+a.w/2+right)/2,a.y-12];
  }else if(b.type==='mergeDecision' && !e.loopEnter){const startY=a.y+a.h/2,endY=b.y-b.h/2;const startX=a.type==='fork'?Math.max(a.x-a.w/2+5,Math.min(a.x+a.w/2-5,b.x)):a.x;const mid=(startY+endY)/2;e.points=[[startX,startY],[startX,mid],[b.x,mid],[b.x,endY]];
  }else if(e.loopEnter){const endY=b.y-b.h/2;const startY=a.y+a.h/2;e.points=[[a.x,startY],[a.x,(startY+endY)/2],[b.x,(startY+endY)/2],[b.x,endY]];e.labelPosition=[a.x+12,(startY+endY)/2-8];e.labelAnchor='start';}
 }
 for(const r of regions){
  const members=new Set(r.nodes),ns=r.nodes.map(id=>byId.get(id));
  const pts=edges.filter(e=>members.has(e.from)&&members.has(e.to)).flatMap(e=>e.points||[]);
  const left=Math.min(...ns.map(n=>n.x-n.w/2),...pts.map(p=>p[0]))-24;
  const top=Math.min(...ns.map(n=>n.y-n.h/2),...pts.map(p=>p[1]))-24;
  const right=Math.max(...ns.map(n=>n.x+n.w/2),...pts.map(p=>p[0]))+24;
  const bottom=Math.max(...ns.map(n=>n.y+n.h/2),...pts.map(p=>p[1]))+24;
  r.bounds={x:left,y:top,w:right-left,h:bottom-top};
  for(const e of edges.filter(e=>e.type==='interrupt'&&members.has(e.from))){const a=byId.get(e.from),b=byId.get(e.to);const end=b.y-b.h/2; if(end<=bottom+14)throw Error('中斷處理節點空間不足');e.points=[[a.x,a.y+a.h/2],[a.x,bottom-14],[a.x+10,bottom+3],[a.x-10,bottom-3],[a.x,bottom+14],[a.x,end-10],[b.x,end-10],[b.x,end]];}
 }
 return {...g,nodes,edges,regions,width:Math.max(420,rootWidth+100,...nodes.map(n=>n.x+n.w/2+55)),height:Math.max(220,y),laneW:0};
}
