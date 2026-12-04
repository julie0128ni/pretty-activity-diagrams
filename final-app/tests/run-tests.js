#!/usr/bin/env node
/*
 * Automated tests (Node.js, no dependencies):  node final-app/tests/run-tests.js
 *
 * 1. Parser       — every example parses; invalid input fails with a position.
 * 2. Semantics    — the process-algebra constructs map to the right UML elements.
 * 3. Geometry     — for every example: arrow endpoints lie on the target outline,
 *                   routes are orthogonal, nodes do not overlap, nodes sit in their
 *                   own partition, regions contain their members, no NaN.
 * 4. Renderer     — SVG output, external Diagram Models, model validation,
 *                   registering a new symbol without touching other modules.
 */
'use strict';
const path = require('path');
const AD = require(path.join(__dirname, '..', 'src', 'node-entry.js'));
require(path.join(__dirname, '..', 'examples', 'examples.js'));

let passed = 0;
const failures = [];
function test(name, fn) {
  try { fn(); passed++; } catch (err) { failures.push(`${name}\n    ${err.message}`); }
}
function assert(cond, message) { if (!cond) throw new Error(message || 'assertion failed'); }
function throwsMatching(fn, pattern) {
  try { fn(); } catch (err) { assert(pattern.test(err.message), `error "${err.message}" does not match ${pattern}`); return err; }
  throw new Error('expected an error');
}

const build = (pa, ctx = {}) => AD.buildActivityDiagram(AD.parseProcessAlgebra(pa), ctx);
const draw = (pa, ctx = {}) => AD.layoutDiagram(build(pa, ctx));
const kinds = (m) => m.nodes.map((n) => n.kind);
const count = (m, k) => m.nodes.filter((n) => n.kind === k).length;
const valid = AD.examples.filter((e) => !e.category.startsWith('Invalid'));
const invalid = AD.examples.filter((e) => e.category.startsWith('Invalid'));

// ---------------- 1. parser ----------------
for (const ex of valid) test(`parse: ${ex.name}`, () => AD.parseProcessAlgebra(ex.pa));
for (const ex of invalid) test(`reject: ${ex.name}`, () => {
  let err;
  try { AD.renderFromProcessAlgebra(ex.pa, ex.context); } catch (e) { err = e; }
  assert(err, 'expected an error');
  assert(err.message.length > 10, 'error message should explain the problem');
});
test('parse error carries line and column', () => {
  const err = throwsMatching(() => AD.parseProcessAlgebra('i1 . (\n  i2 . C'), /line 2/);
  assert(err.position != null && err.stage === undefined, 'position expected');
});
test('mixed chain operators need parentheses', () => throwsMatching(() => AD.parseProcessAlgebra('i1 . C >> i2 . C alt i3 . C'), /parenthes/i));
test('alt guard list needs exactly two conditions', () => throwsMatching(() => AD.parseProcessAlgebra('(i1 . C) alt [a] (i2 . C)'), /two/));
test('sequence-diagram fragments are rejected', () => throwsMatching(() => AD.parseProcessAlgebra('(opt[x]: i1 . C)'), /sequence-diagram/));
test('weak sequencing (seq) is rejected', () => throwsMatching(() => AD.parseProcessAlgebra('i1 seq i2 . C'), /weak sequencing/));
test('strict is a synonym of "."', () => assert(AD.parseProcessAlgebra('i1 strict C').type === 'prefix'));
test('loop bounds are parsed', () => { const a = AD.parseProcessAlgebra('(loop(2,5)[x]: i1 . C)'); assert(a.min === 2 && a.max === 5 && a.cond === 'x'); });

// ---------------- 2. semantics ----------------
test('◉ and 0 are flow finals (instructor: termination of the current flow)', () => {
  assert(count(build('i1 . ◉'), 'flowFinal') === 1 && count(build('i1 . ◉'), 'activityFinal') === 0);
  assert(count(build('i1 . 0'), 'flowFinal') === 1);
});
test('activityFinal attribute turns ◉ into an activity final (assignment T12)', () => {
  const m = build('([activityFinal]: i1 . ◉)');
  assert(count(m, 'activityFinal') === 1 && count(m, 'flowFinal') === 0);
});
test('C and © are continuations, not final nodes', () => {
  const m = build('(i1 . C) alt (i2 . ©)');
  assert(count(m, 'merge') === 1, 'both branches continue into a merge');
  assert(count(m, 'activityFinal') === 0 && count(m, 'flowFinal') === 0, 'C never creates a final node');
});
// Assignment: "C indicates that execution continues into an enclosing process. It should not
// automatically be drawn as a final node." (review of C-2 by P01)
test('top-level C is a continuation connector, not an Activity Final', () => {
  const m = build('i1 . C');
  assert(count(m, 'activityFinal') === 0 && count(m, 'flowFinal') === 0, 'no final node');
  const c = m.nodes.find((n) => n.kind === 'connector');
  assert(c && c.continuation && c.label === 'C', 'continuation connector');
  const a = m.nodes.find((n) => n.interaction === 'i1');
  assert(m.edges.some((e) => e.source === a.id && e.target === c.id), 'i1 flows into the connector');
});
test('every registered symbol kind is classified in AD.kinds (C-3 review by P01)', () => {
  const classified = new Set([...AD.kinds.ACTION_KINDS, ...AD.kinds.OBJECT_KINDS, ...AD.kinds.CONTROL_KINDS]);
  const missing = AD.symbols.kinds().filter((k) => !classified.has(k));
  assert(!missing.length, 'unclassified kinds: ' + missing.join(', '));
});
test('top-level ◉ / 0 still end without a continuation connector', () => {
  assert(count(build('i1 . ◉'), 'connector') === 0 && count(build('i1 . 0'), 'connector') === 0);
});
test('alt -> decision + merge with guards', () => {
  const m = build('(i1 . C) alt [approved, rejected] (i2 . C)');
  assert(count(m, 'decision') === 1 && count(m, 'merge') === 1);
  const guards = m.edges.map((e) => e.guard).filter(Boolean);
  assert(guards.includes('[approved]') && guards.includes('[rejected]'), guards.join());
});
test('a merge is never drawn as a join (and vice versa)', () => {
  assert(count(build('(i1 . C) alt (i2 . C)'), 'join') === 0);
  assert(count(build('(i1 . C) par (i2 . C)'), 'merge') === 0);
});
test('par -> fork + join', () => { const m = build('(i1 . C) par (i2 . C)'); assert(count(m, 'fork') === 1 && count(m, 'join') === 1); });
test('fork(...) >> join[cond] -> join specification', () => {
  const m = build('fork(i1 . C, i2 . C, i3 . C) >> join[ready] >> i4 . C');
  const j = m.nodes.find((n) => n.kind === 'join');
  assert(j && j.joinSpec === 'ready');
  assert(m.edges.filter((e) => e.target === j.id).length === 3);
});
test('fork without join is an error', () => throwsMatching(() => build('fork(i1 . C, i2 . C) >> i3 . C'), /join/));
test('anything after a termination is unreachable', () => throwsMatching(() => build('(i1 . 0) >> i2 . C'), /Unreachable/));
test('loop -> merge, decision, backward flow and [else] exit', () => {
  const m = build('(loop(1,3)[retry]: i1 . C) >> i2 . C');
  assert(m.edges.some((e) => e.route === 'loopBack'), 'backward flow');
  assert(m.edges.some((e) => e.guard === '[else]' && e.route === 'loopExit'), 'else exit');
  assert(m.edges.some((e) => e.guard === '[retry]' && e.constraint === '{min = 1, max = 3}'));
});
test('ref -> CallBehaviorAction, not expanded', () => { const m = build('ref Payment >> i1 . C'); assert(m.nodes.some((n) => n.kind === 'call' && n.label === 'Payment')); });
test('interaction labels come from the definitions', () => {
  const m = build('i1 . C', { interactions: { i1: 'Receive Order' } });
  assert(m.nodes.some((n) => n.label === 'Receive Order'));
});
test('flat definitions object (P02 format) is accepted', () => assert(build('i1 . C', { i1: 'Receive Order' }).nodes.some((n) => n.label === 'Receive Order')));
test('special action kinds from the definitions', () => {
  const m = build('i1 . i2 . i3 . C', { interactions: { i1: { label: 'A', kind: 'accept' }, i2: { label: 'S', kind: 'send' }, i3: { label: 'T', kind: 'acceptTime' } } });
  for (const k of ['accept', 'send', 'acceptTime']) assert(kinds(m).includes(k), k);
});
test('swimlanes: actions are assigned to partitions', () => {
  const m = build('([swimlanes["A", "B"]]: ([inlane["A"]]: i1 . C) >> ([inlane["B"]]: i2 . C))');
  const lanes = new Map(m.partitions.map((p) => [p.id, p.label]));
  assert(lanes.get(m.nodes.find((n) => n.interaction === 'i1').lane) === 'A');
  assert(lanes.get(m.nodes.find((n) => n.interaction === 'i2').lane) === 'B');
});
test('nested partitions keep their parent', () => {
  const m = build('([swimlanes["Company": "Sales", "Ops"]]: ([inlane["Sales"]]: i1 . C))');
  const company = m.partitions.find((p) => p.label === 'Company');
  assert(m.partitions.filter((p) => p.parent === company.id).length === 2);
});
test('swimlanes[object] takes lanes from the definitions', () => {
  const m = build('([swimlanes[object]]: i1 . i2 . C)', { interactions: { i1: { lane: 'Buyer' }, i2: { lane: 'Seller' } } });
  assert(m.partitions.map((p) => p.label).join() === 'Buyer,Seller');
});
test('notinlane leaves the only other partition', () => {
  const m = build('([swimlanes["A", "B"]]: ([notinlane["A"]]: i1 . C))');
  assert(m.partitions.find((p) => p.id === m.nodes.find((n) => n.interaction === 'i1').lane).label === 'B');
});
test('an action outside every partition is an error when swimlanes are used', () => throwsMatching(() => build('([swimlanes["A", "B"]]: i1 . C)'), /partition/));
test('interrupt -> interruptible region with accept event and interrupting edge', () => {
  const m = build('([interrupt[i3: i4 . C]]: i1 . i2 . C)');
  const r = m.regions.find((x) => x.kind === 'interruptible');
  const acc = m.nodes.find((n) => n.kind === 'accept');
  assert(r && acc && r.members.includes(acc.id), 'accept inside region');
  const e = m.edges.find((x) => x.kind === 'interrupt');
  assert(e && e.source === acc.id && !r.members.includes(e.target), 'interrupting edge leaves the region');
});
test('catch -> exception edge into the handler exception pin; handler has no outgoing flow', () => {
  const m = build('([catch["E": i3 . C]]: i1 . raise["E"]) >> i4 . C');
  const ex = m.edges.find((e) => e.kind === 'exception');
  assert(ex && ex.label === 'E' && ex.targetPin);
  const handler = m.nodes.find((n) => n.interaction === 'i3');
  assert(handler.pins.some((p) => p.role === 'exception'));
  assert(!m.edges.some((e) => e.source === handler.id), 'handler completion is implicit');
  const raise = m.nodes.find((n) => n.kind === 'raise');
  assert(!m.edges.some((e) => e.source === raise.id), 'raise has no normal successor');
});
// Review of C-2 by P02: a catch whose protected body and handlers all terminate has no normal exit.
test('catch: protected body and handler both terminate -> nothing can follow', () => {
  throwsMatching(() => build('([catch["E": i3 . 0]]: i1 . 0) >> i2 . C'), /unreachable|never reached|cannot be reached/i);
  const m = build('([catch["E": i3 . 0]]: i1 . 0)');
  assert(count(m, 'connector') === 0, 'no continuation after a fully terminating catch');
});
test('catch: protected body terminates but the handler continues -> successor is reachable', () => {
  const m = build('([catch["E": i3 . C]]: i1 . 0) >> i2 . C');
  assert(m.nodes.some((n) => n.interaction === 'i2'));
});
test('inline object node uses the matching pins', () => {
  const m = build('i1 . o1 . i2 . C', { interactions: { i1: { outputs: ['doc'] }, o1: { label: 'doc', kind: 'object' }, i2: { inputs: ['doc'] } } });
  const flows = m.edges.filter((e) => e.kind === 'object');
  const obj = m.nodes.find((n) => n.kind === 'object');
  assert(flows.length === 2, 'two object flows');
  assert(flows.find((e) => e.target === obj.id).sourcePin, 'producer output pin');
  assert(flows.find((e) => e.source === obj.id).targetPin, 'consumer input pin');
});
test('several object flows between pins (metadata objectFlows)', () => {
  const ex = AD.examples.find((e) => e.name === 'Several pins and object flows');
  const m = build(ex.pa, ex.context);
  assert(m.nodes.filter((n) => n.kind === 'object').length === 2);
  assert(m.edges.filter((e) => e.kind === 'object' && (e.sourcePin || e.targetPin)).length === 4);
});
test('object flow to an undeclared pin is reported', () => throwsMatching(() => build('i1 . i2 . C', { interactions: { i1: { outputs: ['a'] } }, objectFlows: [{ from: 'i1', fromPin: 'b', to: 'i2', object: 'X' }] }), /no output pin "b"/));
test('notes attach to interactions', () => {
  const m = build('i1 . C', { interactions: { i1: { note: 'hello' } }, notes: [{ text: 'second', attachTo: 'i1' }] });
  assert(m.notes.length === 2 && m.notes.every((q) => q.attachTo));
});

// ---------------- 3. geometry ----------------
function onOutline(model, ref, q, pinId) {
  const index = AD.geometry.indexOf(model);
  const s = AD.geometry.shapeOf(index, ref);
  const eps = 0.6;
  if (pinId) {
    const owner = s.node || { ...s.region, x: s.x, y: s.y };
    const pin = owner.pins.find((p) => p.id === pinId);
    const g = AD.symbols.pinGeometry(owner, pin);
    return Math.abs(g.outer[0] - q[0]) < eps && Math.abs(g.outer[1] - q[1]) < eps;
  }
  const dx = q[0] - s.x, dy = q[1] - s.y, hw = s.w / 2, hh = s.h / 2;
  if (s.shape === 'circle') return Math.abs(Math.hypot(dx, dy) - hw) < eps;
  if (s.shape === 'diamond') return Math.abs(Math.abs(dx) / hw + Math.abs(dy) / hh - 1) < 0.03;
  const inside = Math.abs(dx) <= hw + eps && Math.abs(dy) <= hh + eps;
  const onSide = Math.abs(Math.abs(dx) - hw) < eps || Math.abs(Math.abs(dy) - hh) < eps;
  if (s.shape === 'accept' || s.shape === 'send') return inside; // notch or point
  return inside && onSide;
}

for (const ex of valid) {
  test(`geometry: ${ex.name}`, () => {
    const m = draw(ex.pa, ex.context);
    const json = JSON.stringify(m);
    assert(!/null|NaN/.test(JSON.stringify(m.nodes.map((n) => [n.x, n.y, n.w, n.h]))), 'node coordinates must be numbers');
    assert(!json.includes('NaN'), 'no NaN anywhere');
    for (const e of m.edges) {
      assert(e.points && e.points.length >= 2, `edge ${e.id} has a route`);
      for (let i = 0; i < e.points.length - 1; i++) {
        const [p, q] = [e.points[i], e.points[i + 1]];
        assert(Math.abs(p[0] - q[0]) < 0.05 || Math.abs(p[1] - q[1]) < 0.05, `edge ${e.id} segment ${i} is not orthogonal`);
      }
      assert(onOutline(m, e.target, e.points[e.points.length - 1], e.targetPin), `edge ${e.id} (${e.source}->${e.target}) arrow tip is not on the target outline`);
      assert(onOutline(m, e.source, e.points[0], e.sourcePin), `edge ${e.id} does not start on the source outline`);
    }
    const boxes = m.nodes.map((n) => ({ n, l: n.x - n.w / 2, r: n.x + n.w / 2, t: n.y - n.h / 2, b: n.y + n.h / 2 }));
    for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
      const [a, b] = [boxes[i], boxes[j]];
      const overlap = a.l < b.r - 1 && b.l < a.r - 1 && a.t < b.b - 1 && b.t < a.b - 1;
      assert(!overlap, `nodes ${a.n.id} (${a.n.label || a.n.kind}) and ${b.n.id} (${b.n.label || b.n.kind}) overlap`);
    }
    for (const n of m.nodes) {
      if (!n.lane) continue;
      const p = m.partitions.find((x) => x.id === n.lane);
      assert(n.x - n.w / 2 >= p.x && n.x + n.w / 2 <= p.x + p.w, `${n.label} lies outside its partition ${p.label}`);
    }
    for (const r of m.regions) for (const id of r.members || []) {
      const n = m.nodes.find((x) => x.id === id);
      if (!n) continue;
      assert(n.x - n.w / 2 >= r.x && n.x + n.w / 2 <= r.x + r.w && n.y - n.h / 2 >= r.y && n.y + n.h / 2 <= r.y + r.h, `${n.label} lies outside region ${r.id}`);
    }
    assert(m.width > 0 && m.height > 0, 'canvas size');
    for (const n of m.nodes) assert(n.x - n.w / 2 >= 0 && n.y - n.h / 2 >= 0 && n.x + n.w / 2 <= m.width && n.y + n.h / 2 <= m.height, `${n.id} is outside the canvas`);
  });
}

// ---------------- 4. renderer ----------------
test('SVG: white background, black strokes, one group per node', () => {
  const r = AD.renderFromProcessAlgebra('i1 . i2 . ◉', { interactions: { i1: 'A', i2: 'B' } });
  assert(r.svg.startsWith('<svg') && r.svg.includes('fill="#fff"'));
  assert(!/stroke="#(?!000|fff)/i.test(r.svg), 'only black strokes (white halos for labels)');
  assert((r.svg.match(/data-kind="/g) || []).length >= r.model.nodes.length);
  assert(!r.svg.includes('NaN'));
});
test('SVG: labels are XML-escaped', () => {
  const r = AD.renderFromProcessAlgebra('i1 . C', { interactions: { i1: 'Check <x> & "y"' } });
  assert(r.svg.includes('Check &lt;x&gt; &amp; &quot;y&quot;'));
});
test('external positioned model renders without our parser or layout', () => {
  const svg = AD.renderActivityDiagram(AD.examples.sampleModel);
  assert(svg.includes('data-edge="e9"') && svg.includes('Coordinates in this model'));
});
test('external model with supplied edge points keeps them', () => {
  const m = { nodes: [{ id: 'a', kind: 'action', label: 'A', x: 100, y: 50 }, { id: 'b', kind: 'action', label: 'B', x: 100, y: 200 }],
    edges: [{ id: 'e', kind: 'control', source: 'a', target: 'b', points: [[100, 70], [40, 70], [40, 180], [100, 180]] }] };
  assert(AD.renderActivityDiagram(m).includes('M100 70L40 70L40 180L100 180'));
});
test('invalid models are rejected with reasons', () => {
  throwsMatching(() => AD.renderActivityDiagram({ nodes: [{ id: 'a', kind: 'hexagon', x: 0, y: 0 }], edges: [] }), /unknown kind/);
  throwsMatching(() => AD.renderActivityDiagram({ nodes: [{ id: 'a', kind: 'action', x: 0, y: 0 }], edges: [{ id: 'e', kind: 'control', source: 'a', target: 'zz' }] }), /target "zz"/);
});
test('new symbols can be registered without changing other modules', () => {
  AD.symbols.register('testDiamondAction', { shape: 'rect', measure: () => ({ w: 60, h: 30, lines: ['T'] }), draw: (n) => `<rect data-test="yes" x="${n.x}" y="${n.y}"/>` });
  const svg = AD.renderActivityDiagram({ nodes: [{ id: 'x', kind: 'testDiamondAction', x: 50, y: 50 }], edges: [] });
  assert(svg.includes('data-test="yes"'));
});
test('every registered UML kind can be drawn', () => {
  const nodes = AD.symbols.kinds().filter((k) => k !== 'testDiamondAction').map((kind, i) => ({ id: 'k' + i, kind, label: kind, x: 120, y: 60 + i * 80 }));
  const svg = AD.renderActivityDiagram({ nodes, edges: [] });
  for (const n of nodes) assert(svg.includes(`data-kind="${n.kind}"`), n.kind);
});

// ---------------- report ----------------
const total = passed + failures.length;
if (failures.length) {
  console.log(`FAILED ${failures.length} of ${total} tests:\n`);
  for (const f of failures) console.log('  ✗ ' + f + '\n');
  process.exitCode = 1;
} else {
  console.log(`All ${total} tests passed.`);
}
