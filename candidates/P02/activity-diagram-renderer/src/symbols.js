'use strict';
const NS='http://www.w3.org/2000/svg';
function el(tag,attrs={},parent=null){const n=document.createElementNS(NS,tag);for(const [k,v] of Object.entries(attrs))if(v!=null)n.setAttribute(k,String(v));if(parent)parent.append(n);return n}
function label(g,x,y,text,opts={}){const t=el('text',{x,y,'text-anchor':'middle','dominant-baseline':'middle','font-size':14,fill:'#000',...opts},g);t.textContent=text;return t}
function multiline(g,x,y,lines){lines.forEach((v,i)=>label(g,x,y+(i-(lines.length-1)/2)*19,v))}
const lineStyle={stroke:'#000','stroke-width':1.5,fill:'none','stroke-linejoin':'round','stroke-linecap':'round'};
function drawNode(g,n){const {x,y,w,h,type}=n;const q=el('g',{'data-id':n.id,'data-kind':type},g);const left=x-w/2,top=y-h/2;const outline={...lineStyle,fill:'#fff'};const box=(rx=0)=>el('rect',{x:left,y:top,width:w,height:h,rx,...outline},q);const path=d=>el('path',{d,...outline},q);
 if(type==='initial')el('circle',{cx:x,cy:y,r:w/2,fill:'#000'},q);
 else if(type==='activityFinal'||type==='flowFinal'){el('circle',{cx:x,cy:y,r:w/2,...outline},q);if(type==='activityFinal')el('circle',{cx:x,cy:y,r:w/2-4,fill:'#000'},q);else el('path',{d:`M${x-8} ${y-8}L${x+8} ${y+8} M${x+8} ${y-8}L${x-8} ${y+8}`,...lineStyle},q)}
 else if(type==='decision'||type==='merge')path(`M${x} ${top} L${left+w} ${y} L${x} ${top+h} L${left} ${y} Z`);
 else if(type==='fork'||type==='join'){el('rect',{x:left,y:top,width:w,height:h,fill:'#000'},q);if(n.joinLabel){const j=n.joinLabel;label(q,j.x,j.y,j.text,{'font-size':12,'text-anchor':j.anchor,'data-join-spec':'true'})}}
 else{if(type==='send')path(`M${left} ${top}H${left+w-18}L${left+w} ${y}L${left+w-18} ${top+h}H${left}Z`);else if(type==='accept')path(`M${left} ${top}H${left+w}V${top+h}H${left}L${left+18} ${y}Z`);else box(['object','dataStore','centralBuffer'].includes(type)?0:12);
 let lines=n.lines; if(type==='dataStore')lines=['«datastore»',...lines];if(type==='centralBuffer')lines=['«centralBuffer»',...lines];if(type==='raise')lines=['«raiseException»',...lines];multiline(q,x+(type==='accept'?8:type==='send'?-8:0),y-(type==='call'?5:0),lines);
 if(type==='call'){const bx=left+w-19,by=top+h-12;el('path',{d:`M${bx} ${by-8}V${by+4} M${bx-8} ${by+4}V${by-3}H${bx+8}V${by+4}`,...lineStyle},q)}
 if(n.exceptionInput){const [px,py]=exceptionPoint(n);el('rect',{x:px,y:py-6,width:12,height:12,...outline,'data-exception-input':'true'},q);}
 for(const [key,side] of [['inputs',-1],['outputs',1]]){const pins=n[key]||[];pins.forEach((name,i)=>{const py=y+(i-(pins.length-1)/2)*28,px=x+side*w/2;el('rect',{x:side<0?px-12:px,y:py-6,width:12,height:12,...outline},q);label(q,px+side*15,py-10,name,{'font-size':11,'text-anchor':side<0?'end':'start','paint-order':'stroke',stroke:'white','stroke-width':3})})}}
 return q}
