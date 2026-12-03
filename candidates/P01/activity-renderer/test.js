import assert from 'node:assert/strict';import {parse} from './parser.js';import {build,layout} from './graph.js';import {examples} from './examples.js';
for(const e of examples){let g=layout(build(parse(e.source),e.metadata),e.metadata.positions);assert(g.nodes.length>1);assert(g.edges.every(e=>g.nodes.some(n=>n.id===e.from)&&g.nodes.some(n=>n.id===e.to)));assert(g.nodes.every(n=>Number.isFinite(n.x)&&Number.isFinite(n.y)));console.log('PASS',e.name)}
let g=build(parse('fork(i1 . C, i2 . C) >> join[all] >> i3 . C'));assert.equal(g.nodes.filter(n=>n.type==='fork').length,1);assert.equal(g.nodes.filter(n=>n.type==='join').length,1);assert.throws(()=>parse('pseudo(initial)'));assert.throws(()=>parse('i1 .'));console.log('PASS structural checks');
const graphOf=i=>build(parse(examples[i].source),examples[i].metadata);
const six=graphOf(5);assert.deepEqual(six.nodes.map(n=>n.type),['initial','accept','call','send','action','activityFinal']);
const seven=graphOf(6);assert(seven.edges.some(e=>e.type==='object'&&e.fromPin==='report'));assert(seven.edges.some(e=>e.type==='object'&&e.toPin==='report'));
const eight=graphOf(7);const interrupt=eight.edges.find(e=>e.type==='interrupt');assert(interrupt);assert(eight.regions[0].nodes.includes(interrupt.from));assert(!eight.regions[0].nodes.includes(interrupt.to));assert(!eight.edges.some(e=>e.to===interrupt.from));console.log('PASS examples 06–08 regression checks');
// Geometry regression: guarded alternatives enter/leave distinct diamond vertices.
import {diamondRoute} from './renderer.js';
const choice=layout(graphOf(1));
const decision=choice.nodes.find(n=>n.type==='decision'),merge=choice.nodes.find(n=>n.type==='merge');
const left=choice.nodes.find(n=>n.label==='Approve request'),right=choice.nodes.find(n=>n.label==='Reject request');
const dl=diamondRoute(decision,left),dr=diamondRoute(decision,right);
assert(dl.d.startsWith(`M${decision.x-decision.w/2},${decision.y} `));
assert(dr.d.startsWith(`M${decision.x+decision.w/2},${decision.y} `));
assert(dl.lx<decision.x&&dr.lx>decision.x);assert.equal(dl.anchor,'middle');assert.equal(dr.anchor,'middle');
assert(diamondRoute(left,merge).d.endsWith(`H${merge.x-merge.w/2}`));
assert(diamondRoute(right,merge).d.endsWith(`H${merge.x+merge.w/2}`));
console.log('PASS decision/merge vertex and guard position regression');
assert.equal(examples.length,9);
assert(!seven.edges.some(e=>e.from==='n2'&&e.to==='n3'&&e.type==='control'));
console.log('PASS nine required examples and object-flow-only data path');
// UML 2.4.1 chapter 12 control-node degree checks for the nine examples.
for(const [i,ex] of examples.entries()){
 const g=graphOf(i);
 for(const n of g.nodes){const incoming=g.edges.filter(e=>e.to===n.id),outgoing=g.edges.filter(e=>e.from===n.id);
 if(n.type==='initial')assert.equal(incoming.length,0);
 if(n.type==='decision'){assert.equal(incoming.length,1);assert(outgoing.length>=2);assert(outgoing.every(e=>e.label.startsWith('[')&&e.label.endsWith(']')));}
 if(n.type==='merge'){assert(incoming.length>=2);assert.equal(outgoing.length,1);}
 if(n.type==='fork'){assert.equal(incoming.length,1);assert(outgoing.length>=2);}
 if(n.type==='join'){assert(incoming.length>=1);assert.equal(outgoing.length,1);}
 if(['flowFinal','activityFinal'].includes(n.type))assert.equal(outgoing.length,0);
 }
}
const loop=graphOf(4);assert(loop.nodes.some(n=>n.label.includes(':= 0')));assert(loop.edges.some(e=>e.label.includes('< 3')&&e.label.includes('< 1')));assert(loop.edges.some(e=>e.label==='[else]'&&loop.nodes.find(n=>n.id===e.to).label==='Close request'));
assert(build(parse('([catch["Error": i2 . C]]: i1 . C)')).nodes.some(n=>n.type==='exceptionGroup'));
console.log('PASS UML control-node degree, bounded-loop and handler checks');

const loopView=layout(loop,examples[4].metadata.positions);
assert.equal(loopView.nodes.filter(n=>n.type==='mergeDecision').length,1);
assert.equal(loopView.nodes.filter(n=>['merge','decision'].includes(n.type)).length,0);
const md=loopView.nodes.find(n=>n.type==='mergeDecision');
assert.equal(loopView.edges.filter(e=>e.to===md.id).length,2);
assert.equal(loopView.edges.filter(e=>e.from===md.id).length,2);
const back=loopView.edges.find(e=>e.to===md.id&&e.points);
assert(back.points[1][1]>back.points[0][1]);
assert.equal(loop.nodes.filter(n=>['merge','decision'].includes(n.type)).length,2);
console.log('PASS combined merge/decision presentation and loop return route');

// V8: user-reported expressions, no example-specific positions/routes.
const userCases=[
 '(loop[retry]: i1 . C) >> i2 . C',
 '(loop(3,3): i1 . C) >> i2 . C',
 '(i1 . C) alt (fork(i2 . C, i3 . C) >> join >> i4 . C)',
 '(loop[retry]: i1 . i2 . i3 . C) >> i4 . C',
 '(loop[retry]: ((i1 . C) alt (i2 . C))) >> i3 . C',
 '(loop[outer]: (loop[inner]: i1 . C)) >> i2 . C',
 '(i1 . C) alt ((loop[retry]: i2 . C) >> i3 . C)',
 'fork(i1 . C, (loop[retry]: i2 . C)) >> join >> i3 . C',
 'fork(i1 . C, i2 . C, i3 . C) >> join >> i4 . C',
 '(i1 . C) alt (i2 . C) alt (i3 . C)'
];
for(const [i,source] of userCases.entries()){
 const v=layout(build(parse(source))),map=new Map(v.nodes.map(n=>[n.id,n]));
 assert(v.edges.every(e=>map.has(e.from)&&map.has(e.to)));
 for(const e of v.edges.filter(e=>e.backLoop&&!e.exitLoop)){
  const a=map.get(e.from),b=map.get(e.to);assert(e.points.length>=5);assert.deepEqual(e.points[0],[a.x,a.y+a.h/2]);assert.deepEqual(e.points.at(-1),[b.x-b.w/2,b.y]);assert(e.points[1][1]>e.points[0][1]);assert(e.points[2][0]<a.x-a.w/2);
 }
 for(const a of v.nodes)for(const b of v.nodes){if(a.id>=b.id)continue;assert(Math.abs(a.x-b.x)>=(a.w+b.w)/2||Math.abs(a.y-b.y)>=(a.h+b.h)/2,`overlap ${i+1}: ${a.id}/${b.id}`);}
 if(i===0)assert(v.edges.some(e=>e.loopEnter&&e.label==='[retry]'));
 if(i===1){assert(v.edges.some(e=>e.loopEnter&&e.label==='[count2 < 3]'));assert(!v.edges.some(e=>e.label.includes('true')));}
 if(i===2){const left=v.nodes.find(n=>n.label==='i1'),fork=v.nodes.find(n=>n.type==='fork'),join=v.nodes.find(n=>n.type==='join');assert(fork.x-fork.w/2>left.x+left.w/2);assert(join.x-join.w/2>left.x+left.w/2);assert.equal(v.edges.filter(e=>e.to===join.id).length,2);}
 console.log('PASS V8 custom '+(i+1),source);
}
import {validate,checkGraph,prepareMetadata} from './validation.js';
for(const e of examples){validate(parse(e.source),e.metadata);checkGraph(build(parse(e.source),e.metadata));}
for(const m of [null,[],{interactions:[]},{interactions:{i1:{type:'signal'}}},{interactions:{i1:{inputs:'x'}}},{positions:{n1:{x:'a',y:0}}}])assert.throws(()=>validate(parse('i1 . C'),m));
assert.throws(()=>validate(parse('(i1 . C) alt [x] (i2 . C)'),{}));assert.throws(()=>validate(parse('(loop(,3): i1 . C)'),{}));
assert.equal(validate(parse('i1 . C'),{}).length,1);
let old=structuredClone(examples[6].metadata);assert(prepareMetadata(old,examples[6],'i1 . C').length>0);assert(!old.positions&&!old.objectFlows);
const parallelLoop=layout(build(parse(userCases[7])));const loopNode=parallelLoop.nodes.find(n=>n.type==='mergeDecision');const forkEntry=parallelLoop.edges.find(e=>e.to===loopNode.id&&!e.backLoop);assert.deepEqual(forkEntry.points.at(-1),[loopNode.x,loopNode.y-loopNode.h/2]);
console.log('PASS V9 input validation, stale metadata, graph validation and fork-loop anchor');
for(const source of ['(i1 . C) alt [approved] (i2 . C)','(i1 . C) alt [] (i2 . C)','(i1 . C) alt [approved,] (i2 . C)','(i1 . C) alt (i2 . C) alt [a,b] (i3 . C)'])assert.throws(()=>parse(source),/alt/);
const entry=parallelLoop.edges.find(e=>e.to===loopNode.id&&!e.backLoop),returnEdge=parallelLoop.edges.find(e=>e.to===loopNode.id&&e.backLoop);
assert.deepEqual(entry.points.at(-1),[loopNode.x,loopNode.y-loopNode.h/2]);assert.deepEqual(returnEdge.points.at(-1),[loopNode.x-loopNode.w/2,loopNode.y]);
console.log('PASS V10 strict guard parser and separate loop ports');
import {checkGeometry} from './validation.js';
const interruptLoop='([interrupt[i5 : i6 . C]]: i1 . C >> (loop[retry]: i2 . i3 . C) >> i4 . C) >> i7 . C';
const terminalMix='fork(((i1 . 0) alt [success,failure] (i2 . 0)), ([activityFinal]: i3 . i4 . ◉), i5 . i6 . 0)';
for(const source of [interruptLoop,terminalMix,...examples.map(e=>e.source)]){const ex=examples.find(e=>e.source===source);const meta=ex?.metadata||{};const v=checkGeometry(layout(checkGraph(build(parse(source),meta)),meta.positions));console.log('PASS V11 geometry',source);}
const iv=layout(build(parse(interruptLoop)));const rr=iv.regions[0],ie=iv.edges.find(e=>e.type==='interrupt');assert(rr.bounds);assert(ie.points.some(p=>p[1]>rr.bounds.y+rr.bounds.h));assert(!rr.nodes.includes(ie.to));assert(iv.nodes.some(n=>n.type==='merge'&&iv.edges.some(e=>e.from===n.id&&iv.nodes.find(a=>a.id===e.to).label==='i7')));
assert.throws(()=>build(parse('i1 . 0 >> i2 . C')),/不可達/);
const tv=checkGeometry(layout(checkGraph(build(parse(terminalMix)))));assert.equal(tv.nodes.filter(n=>n.type==='flowFinal').length,3);assert.equal(tv.nodes.filter(n=>n.type==='activityFinal').length,1);
assert.throws(()=>checkGeometry(layout(build(parse('i1 . C')),{n1:{x:100,y:100},n2:{x:100,y:100}})),/重疊/);

// V12: exception handlers are not control-flow edges. Raise terminates its scope.
const exceptionCases=[
 '([catch["DataError": i2 . C]]: i1 . C) >> i3 . C',
 '([catch["DataError": i2 . C]]: i1 . raise["DataError"]) >> i3 . C',
 '([catch["DataError": i3 . C, "Timeout": i4 . i5 . C]]: i1 . i2 . C) >> i6 . C',
 '([catch["Outer": i4 . C]]: ([catch["Inner": i2 . raise["Outer"]]]: i1 . raise["Inner"])) >> i5 . C',
 '([catch["Error": i4 . C]]: (i1 . C) alt [ok,error] (i2 . raise["Error"])) >> i3 . C',
 'i1 . raise["Uncaught"]'
];
for(const source of exceptionCases){const raw=checkGraph(build(parse(source)));const view=checkGeometry(layout(raw));assert(view.nodes.length>1);for(const n of view.nodes.filter(n=>n.type==='exceptionGroup')){assert(n.protectedView.nodes.length);assert(n.handlerViews.every(h=>h.view.nodes.length));assert(!view.edges.some(e=>e.type==='exception'));}console.log('PASS V12 exception',source);}
assert.throws(()=>parse('([catch[Error: i2 . C]]: i1 . C)'),/雙引號/);
assert.throws(()=>parse('raise[""]'),/空白/);
assert.throws(()=>build(parse('([catch["E": i2 . C, "E": i3 . C]]: i1 . C)')),/重複/);
assert.throws(()=>build(parse('raise["E"] >> i1 . C')),/不可達/);
const raised=build(parse('i1 . raise["E"]'));assert.equal(raised.nodes.at(-1).type,'raise');assert(!raised.edges.some(e=>e.from===raised.nodes.at(-1).id));

assert.throws(()=>build(parse('([catch["Other": i2 . C]]: raise["E"]) >> i3 . C')), /不可達/);
assert.deepEqual(build(parse('([catch["E": i2 . C]]: raise["E"])')).raised,[]);
assert.deepEqual(build(parse('([catch["E": raise["F"]]]: raise["E"])')).raised,['F']);
console.log('PASS V12 explicit exception names and propagation');
// V13: preserve structured-body entry and supply a symbolic or explicit ValuePin.
const v13raw=build(parse('([catch["E": i2 . C]]: (i1 . C) alt [ok,error] (i3 . raise["E"])) >> i4 . C'),{exceptionValues:{E:'errorObject'}});
const v13group=checkGeometry(layout(checkGraph(v13raw))).nodes.find(n=>n.type==='exceptionGroup');
assert(v13group.protectedView.nodes.some(n=>n.type==='initial'));
assert(v13group.protectedView.edges.some(e=>v13group.protectedView.nodes.find(n=>n.id===e.from)?.type==='initial'&&v13group.protectedView.nodes.find(n=>n.id===e.to)?.type==='decision'));
assert.equal(v13group.protectedView.nodes.find(n=>n.type==='raise').exceptionValue,'errorObject');
assert.equal(build(parse('raise["E"]')).nodes.at(-1).exceptionValue,'exception("E")');
assert.throws(()=>validate(parse('raise["E"]'),{exceptionValues:{E:123}}),/exceptionValues/);
console.log('PASS V13 structured entry and exception values');
