/* gallery.js — one cell per supported UML element (assignment test 14). */
(function () {
  'use strict';
  const AD = window.PrettyAD;

  // Small models without coordinates: layoutDiagram places them (rank layout).
  const n = (id, kind, label, extra = {}) => ({ id, kind, label, ...extra });
  const e = (id, source, target, extra = {}) => ({ id, kind: 'control', source, target, ...extra });
  const model = (nodes, edges = [], more = {}) => ({ version: 1, nodes, edges, regions: [], partitions: [], notes: [], ...more });

  const cells = [
    ['Action', 'OpaqueAction: rounded rectangle, centred label', model([n('a', 'action', 'Validate Payment')])],
    ['Action with long name', 'Label wraps inside the node', model([n('a', 'action', 'Validate the payment details supplied by the customer')])],
    ['Input / output pins', 'Small squares on the action border, with names and types', model([n('a', 'action', 'Calculate Total', { pins: [
      { id: 'p1', name: 'items', type: 'Item[*]', dir: 'in' }, { id: 'p2', name: 'rate', type: 'Real', dir: 'in' }, { id: 'p3', name: 'total', type: 'Money', dir: 'out' }] })])],
    ['CallBehaviorAction', 'Rake symbol in the lower-right corner', model([n('a', 'call', 'Verify Order')])],
    ['AcceptEventAction', 'Concave pentagon with the event name', model([n('a', 'accept', 'Payment Received')])],
    ['Accept time event', 'Hourglass with the time expression', model([n('a', 'acceptTime', 'after 30 days')])],
    ['SendSignalAction', 'Convex pentagon with the signal name', model([n('a', 'send', 'Notify Customer')])],
    ['RaiseExceptionAction', 'Action with its exception input pin', model([n('a', 'raise', 'raise PaymentError', { pins: [{ id: 'p', name: 'exception', type: 'PaymentError', dir: 'in', role: 'value' }] })])],
    ['Object node', '"name : Type" and [state]', model([n('o', 'object', 'order', { type: 'Order', state: 'paid' })])],
    ['Central buffer node', '«centralBuffer» keyword', model([n('o', 'centralBuffer', 'Parts')])],
    ['Data store node', '«datastore» keyword', model([n('o', 'dataStore', 'Customer Records')])],
    ['Initial node', 'Solid black circle', model([n('i', 'initial', '')])],
    ['Activity final', 'Bullseye: ends the whole activity', model([n('f', 'activityFinal', '')])],
    ['Flow final', 'Circle with X: ends only this flow', model([n('f', 'flowFinal', '')])],
    ['Connector (top-level C)', 'Flow continues in the enclosing process', model([n('c', 'connector', 'C')])],
    ['Decision node', 'Diamond with guarded outgoing flows', model([n('d', 'decision', ''), n('a', 'action', 'Ship'), n('b', 'action', 'Refund')],
      [e('e1', 'd', 'a', { guard: '[in stock]' }), e('e2', 'd', 'b', { guard: '[else]' })])],
    ['Merge node', 'Diamond combining alternative flows', model([n('a', 'action', 'Pay by Card'), n('b', 'action', 'Pay Cash'), n('m', 'merge', '')],
      [e('e1', 'a', 'm'), e('e2', 'b', 'm')])],
    ['Fork node', 'Thick bar splitting into concurrent flows', model([n('f', 'fork', ''), n('a', 'action', 'Pack'), n('b', 'action', 'Invoice')],
      [e('e1', 'f', 'a'), e('e2', 'f', 'b')])],
    ['Join node with join specification', 'Thick bar synchronising flows, {joinSpec}', model([n('a', 'action', 'Pack'), n('b', 'action', 'Invoice'), n('j', 'join', '', { joinSpec: 'a and b' })],
      [e('e1', 'a', 'j'), e('e2', 'b', 'j')])],
    ['Control flow', 'Solid line, open arrowhead touching the target', model([n('a', 'action', 'Receive Order'), n('b', 'action', 'Ship Order')], [e('e1', 'a', 'b')])],
    ['Object flow (pin to pin)', 'Object flow between output and input pins', model([
      n('a', 'action', 'Write Report', { pins: [{ id: 'po', name: 'report', dir: 'out', side: 'bottom' }] }),
      n('b', 'action', 'Review Report', { pins: [{ id: 'pi', name: 'report', dir: 'in', side: 'top' }] })],
      [{ id: 'e1', kind: 'object', source: 'a', target: 'b', sourcePin: 'po', targetPin: 'pi' }])],
    ['Note (comment)', 'Dog-eared rectangle with a dashed anchor', model([n('a', 'action', 'Save Record')], [], { notes: [{ id: 'q', text: 'Kept for seven years', attachTo: 'a' }] })]
  ];

  // Composite notations are produced from process algebra (same renderer).
  const fromAlgebra = [
    ['Swimlanes (partitions)', 'Partition headers, borders and a flow crossing lanes',
      '([swimlanes["Customer", "Shop"]]: ([inlane["Customer"]]: i1 . C) >> ([inlane["Shop"]]: i2 . C))', { i1: 'Place Order', i2: 'Ship Order' }, true],
    ['Nested partitions', 'A named partition divided into sub-partitions',
      '([swimlanes["Company": "Sales", "Shipping"]]: ([inlane["Sales"]]: i1 . C) >> ([inlane["Shipping"]]: i2 . C))', { i1: 'Take Order', i2: 'Send Parcel' }, true],
    ['Partition dimensions', 'Two named dimensions: stacked headers, only used combinations',
      '([swimlanes["Role": "Buyer", "Seller"], swimlanes["Phase": "Order", "Pay"]]: ([inlane["Buyer"], inlane["Order"]]: i1 . C) >> ([inlane["Seller"], inlane["Order"]]: i2 . C) >> ([inlane["Seller"], inlane["Pay"]]: i3 . C))', { i1: 'Place Order', i2: 'Confirm', i3: 'Invoice' }, true],
    ['Interruptible region', 'Dashed region, accept event, lightning interrupting edge',
      '([interrupt[i3: i4 . C]]: i1 . i2 . C)', { i1: 'Process Order', i2: 'Complete Order', i3: 'Cancel', i4: 'Roll Back' }, true],
    ['Exception handler', 'Protected node, lightning edge to the handler’s exception input',
      '([catch["DataError": i3 . C]]: i1 . i2 . C)', { i1: 'Load Data', i2: 'Convert Data', i3: 'Log Error' }, true],
    ['Loop', 'Merge, decision with guard, backward flow, [else] exit',
      '(loop(1,5)[more pages]: i1 . C) >> i2 . C', { i1: 'Print Page', i2: 'Staple' }, false]
  ];

  const root = document.getElementById('gallery');
  function cell(title, caption, draw, wide) {
    const fig = document.createElement('figure');
    if (wide) fig.className = 'wide';
    const art = document.createElement('div');
    art.className = 'art';
    fig.append(art);
    const cap = document.createElement('figcaption');
    const b = document.createElement('b'); b.textContent = title;
    const s = document.createElement('span'); s.textContent = caption;
    cap.append(b, s);
    fig.append(cap);
    root.append(fig);
    try { draw(art); } catch (err) { art.innerHTML = ''; const p = document.createElement('p'); p.className = 'err'; p.textContent = err.message; art.append(p); }
  }

  for (const [title, caption, m] of cells) {
    cell(title, caption, (art) => AD.renderActivityDiagram(AD.layoutDiagram(m), art, { title }));
  }
  for (const [title, caption, pa, defs, wide] of fromAlgebra) {
    cell(title, caption, (art) => AD.renderFromProcessAlgebra(pa, { interactions: defs }, art, { title }), wide);
  }
})();
