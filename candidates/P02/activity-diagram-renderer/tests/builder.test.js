'use strict';
const testDefs=Object.fromEntries(Array.from({length:10},(_,i)=>['i'+(i+1),'Action '+(i+1)]));
const regressionCases=[
 ['15_multiple_catch','([catch["InvalidOrder": i3 . 0, "PaymentError": i4 . 0]]: i1 . C) >> (i2 . ◉)'],
 ['16_raise','i1 . raise["InvalidOrder"]'],
 ['16_raise_catch','([catch["InvalidOrder": i3 . 0]]: i1 . raise["InvalidOrder"])'],
 ['19_notinlane','([swimlanes["A","B","C"]]: ([inlane["A"]]: i1 . C) >> ([notinlane["A","B"]]: i2 . C) >> ([inlane["B"]]: i3 . ◉))'],
 ['21_lane_catch','([swimlanes["A","B"]]: ([inlane["A"],catch["Error": i3 . 0]]: i1 . C) >> ([inlane["B"]]: i2 . ◉))'],
 ['23_nested_parallel','(((i1 . C) par (i2 . C)) par (i3 . i4 . C)) >> (i5 . ◉)'],
 ['24_nested_loop','(loop[outer]: i1 . ((loop[inner]: i2 . C) >> (i3 . C))) >> (i4 . ◉)'],
 ['25_max','(loop(5): i1 . C) >> (i2 . ◉)'],
 ['25_min_max','(loop(2,5): i1 . C) >> (i2 . ◉)'],
 ['25_bounds_guard','(loop(2,5)[retryNeeded]: i1 . i2 . C) >> (i3 . ◉)'],
 ['26_named','([swimlanes["Department":"Sales","Warehouse"]]: ([inlane["Department":"Sales"]]: i1 . C) >> ([inlane["Department":"Warehouse"]]: i2 . ◉))'],
 ['26_nested','([swimlanes["Department":"Sales","Warehouse"]]: ([inlane["Department":"Sales"]]: ([swimlanes["Role":"Manager","Clerk"]]: ([inlane["Role":"Manager"]]: i1 . C) >> ([inlane["Role":"Clerk"]]: i2 . C))) >> ([inlane["Department":"Warehouse"]]: i3 . ◉))'],
 ['26_multi','([swimlanes["Dept":"A","B"],swimlanes["Role":"X","Y"]]: ([inlane["Dept":"A"],inlane["Role":"X"]]: i1 . C) >> ([inlane["Dept":"B"],inlane["Role":"Y"]]: i2 . ◉))'],
 ['15_complex_handler','([catch["Error": i3 . i4 . 0]]: i1 . C) >> (i2 . ◉)']
].map(([name,pa])=>({name,pa,defs:testDefs}));
const allCases=[...examples,...regressionCases];
function buildCase(e){return new Builder(e.defs).finish(parsePA(e.pa))}
for(const e of allCases)check('Builder',e.name,()=>{const f=buildCase(e),ids=new Set(f.nodes.map(n=>n.id));assert(ids.size===f.nodes.length,'重複節點 ID');assert(f.edges.every(e=>ids.has(e.source)&&ids.has(e.target)),'連線引用不存在的節點');assert(f.nodes.every(n=>[n.x,n.y,n.w,n.h].every(Number.isFinite)),'無效座標')});
check('Builder','多重 catch 共同來源',()=>{const f=buildCase(regressionCases[0]);const es=f.edges.filter(e=>e.kind==='exception');assert(es.length===2&&es[0].source===es[1].source,'例外來源不正確')});
check('Builder','notinlane 分區',()=>{const f=buildCase(regressionCases[3]);const n=f.nodes.find(n=>n.interaction==='i2');assert(JSON.parse(n.lane).some(id=>f.laneItems[id].name==='C'),'未分配到 C')});
check('Builder','Loop 保留兩菱形',()=>{const f=buildCase(examples[5]);assert(f.nodes.filter(n=>['merge','decision'].includes(n.type)).length===2,'Loop 控制節點數量不正確')});
check('Builder','錯誤 pins 格式',()=>rejects(()=>buildCase({pa:'i1 . ◉',defs:{i1:{inputs:'Order'}}})));
check('Builder','不匹配 pins',()=>rejects(()=>buildCase({pa:'i1 . i2 . ◉',defs:{i1:{outputs:['Invoice']},i2:{kind:'object',label:'Order'}}})));
// Q-1 answered from the instructor's table: © is a continuation (like C) and ◉ ends only the current flow.
// The former check "© is rejected" encoded the provisional assumption that this answer superseded.
check('Builder','© 為延續（Q-1）',()=>{const a=buildCase({pa:'(i1 . ©) alt (i2 . C)',defs:{}}),b=buildCase({pa:'(i1 . C) alt (i2 . C)',defs:{}});assert(JSON.stringify(a.nodes.map(n=>n.type))===JSON.stringify(b.nodes.map(n=>n.type)),'© 應與 C 相同')});
check('Builder','◉ 為 Flow Final（Q-1）',()=>{const f=buildCase({pa:'i1 . ◉',defs:{}});assert(f.nodes.some(n=>n.type==='flowFinal')&&!f.nodes.some(n=>n.type==='activityFinal'),'◉ 應為 Flow Final')});
check('Builder','activityFinal 屬性（Q-1）',()=>{const f=buildCase({pa:'([activityFinal]: i1 . ◉)',defs:{}});assert(f.nodes.some(n=>n.type==='activityFinal')&&!f.nodes.some(n=>n.type==='flowFinal'),'activityFinal 範圍內應為 Activity Final')});
