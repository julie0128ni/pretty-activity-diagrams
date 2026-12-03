'use strict';
function exceptionPoint(n){const pins=n.inputs||[];return [n.x-n.w/2-12,n.y+(pins.length%2?14:0)];}
function pinPoint(n,key,index){const side=key==='inputs'?-1:1;return [n.x+side*(n.w/2+12),n.y+(index-(n[key].length-1)/2)*28];}
 function barPort(n,other,side){return[Math.max(n.x-n.w/2+8,Math.min(n.x+n.w/2-8,other.x)),n.y+side*n.h/2]}
 function anchor(n,side){if(side==='top')return[n.x,n.y-n.h/2];if(side==='bottom')return[n.x,n.y+n.h/2];return[n.x+(side==='left'?-1:1)*n.w/2,n.y]}
function routeEdge(e,a,b,regionMap){let p,q,points;const bar=n=>n.type==='fork'||n.type==='join';if(e.kind==='exception'){const sr=regionMap.get(e.sourceRegion),tr=regionMap.get(e.targetRegion);const idx=e.exceptionIndex||0,count=e.exceptionCount||1;const sy=sr?sr.y+Math.min(sr.h-16,38+idx*14):a.y+(idx-(count-1)/2)*Math.min(20,(a.h-12)/Math.max(1,count-1));p=[sr?sr.x+sr.w:a.x+a.w/2,sy];q=tr?[tr.x-12,tr.y+Math.min(55,tr.h/2)]:exceptionPoint(b);const delta=q[0]-p[0];const track=p[0]+Math.max(24,delta*(0.72-0.4*idx/Math.max(1,count-1)));const z=p[0]+Math.min(24+idx*12,Math.max(10,(track-p[0])/2));points=[p,[z-6,p[1]],[z+3,p[1]-7],[z-1,p[1]+7],[z+9,p[1]],[track,p[1]],[track,q[1]],q];} 
 else if(e.routeX!=null){const right=e.routeX>a.x;p=anchor(a,right?'right':'left');q=anchor(b,right?'right':'left');points=[p,[e.routeX,p[1]],[e.routeX,q[1]],q]}
 else if(b.y>=a.y){p=bar(a)?barPort(a,b,1):anchor(a,'bottom');q=bar(b)?barPort(b,a,-1):anchor(b,'top');const mid=e.routeBelow?Math.max(p[1]+8,q[1]-22):(p[1]+q[1])/2;points=[p,[p[0],mid],[q[0],mid],q];if(a.type==='decision'&&Math.abs(b.x-a.x)>30){p=anchor(a,b.x<a.x?'left':'right');points=[p,[q[0],p[1]],q];}if(b.type==='merge'&&Math.abs(b.x-a.x)>30){q=anchor(b,a.x<b.x?'left':'right');points=[p,[p[0],q[1]],q];}if(e.kind==='interrupt'){const m=(p[1]+q[1])/2;points=[p,[p[0],m-12],[p[0]+8,m-5],[p[0]-8,m+3],[p[0],m+12],[q[0],m+12],q]}}
 else{p=anchor(a,'right');q=anchor(b,'right');const rx=Math.max(a.x+a.w/2,b.x+b.w/2)+24;points=[p,[rx,p[1]],[rx,q[1]],q]}
 // A data-flow path stays outside the target action and all pin labels.
 if(e.targetPin!=null){p=anchor(a,'bottom');q=pinPoint(b,'inputs',e.targetPin);
  const rx=b.x-b.w/2-pinSpace(b,'inputs')+8,mid=(p[1]+b.y-b.h/2)/2;
  points=[p,[p[0],mid],[rx,mid],[rx,q[1]],q];
 }
 if(e.sourcePin!=null){p=pinPoint(a,'outputs',e.sourcePin);q=anchor(b,'top');
  const rx=a.x+a.w/2+pinSpace(a,'outputs')-8,mid=(a.y+a.h/2+q[1])/2;
  points=[p,[rx,p[1]],[rx,mid],[q[0],mid],q];
 }
 const clean=points.filter((v,i)=>!i||v[0]!==points[i-1][0]||v[1]!==points[i-1][1]);
 return {p,q,clean};
}
