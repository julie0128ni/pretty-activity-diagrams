/*
 * interop.js — read positioned diagram JSON written by other groups' renderers.
 *
 * Supported today: the "positioned diagram JSON" of frankgdi/activity-diagram
 * (README, section "Positioned model"; also what its ActivityPA.compile() returns):
 *
 *   { width, height, title?,
 *     nodes:   [{ id, type, x, y, w, h, label, condition?, pins?: [{ side, offset?, label?, exception? }] }],
 *     edges:   [{ from, to, points: [[x, y], ...], label?, labelAt?, type?: 'object'|'interrupt'|'exception', exceptionPin? }],
 *     swimlanes:        [{ label, x, y, w, h, headers?, headerHeight? }],   // x/y = top-left
 *     partitionHeaders: [{ label, x, y, w, h }],                           // stacked headers of named dimensions
 *     regions:          [{ type: 'interruptible', label?, x, y, w, h, members? }] }
 *
 * Their node x/y are centres and their edge points already end on the outlines,
 * which is our Diagram Model convention, so geometry is copied unchanged.
 * Field names are mapped (type -> kind, from/to -> source/target, swimlanes and
 * partitionHeaders -> nested partitions, ...). Their coordinates are kept, so the
 * picture shows their layout drawn with our symbols.
 */
(function (root) {
  'use strict';
  const AD = (root.PrettyAD = root.PrettyAD || {});

  const FOREIGN_KINDS = {
    action: 'action', initial: 'initial', activityFinal: 'activityFinal', flowFinal: 'flowFinal',
    decision: 'decision', merge: 'merge', fork: 'fork', join: 'join', object: 'object', call: 'call',
    accept: 'accept', send: 'send', raise: 'raise', centralBuffer: 'centralBuffer', dataStore: 'dataStore'
  };

  /** True when the JSON looks like frankgdi/activity-diagram's positioned model. */
  function isFrankModel(json) {
    if (!json || !Array.isArray(json.nodes) || !Array.isArray(json.edges)) return false;
    const n = json.nodes[0], e = json.edges[0];
    const nodeLooks = !n || (typeof n.type === 'string' && n.kind === undefined);
    const edgeLooks = !e || ('from' in e && 'to' in e && !('source' in e));
    return (json.nodes.length + json.edges.length > 0) && nodeLooks && edgeLooks;
  }

  const num = (v) => typeof v === 'number' && Number.isFinite(v);

  function convertPartitions(json, out, warnings) {
    const lanes = (json.swimlanes || []).filter((l) => [l.x, l.y, l.w, l.h].every(num));
    const headers = (json.partitionHeaders || []).filter((h) => [h.x, h.y, h.w, h.h].every(num));
    if (!headers.length) {
      lanes.forEach((l, i) => {
        const labels = Array.isArray(l.headers) && l.headers.length ? l.headers : [l.label || ''];
        if (labels.length > 1) warnings.push(`Swimlane "${l.label}": stacked headers without partitionHeaders are shown as one header`);
        out.partitions.push({ id: `p${i + 1}`, label: labels.join(' / '), x: l.x, y: l.y, w: l.w, h: l.h, headerH: l.headerHeight || 36, parent: null });
      });
      return;
    }
    // Named dimensions: every header row is one level of nested partitions.
    const bottom = Math.max(...lanes.map((l) => l.y + l.h), ...headers.map((h) => h.y + h.h));
    const rows = [...new Set(headers.map((h) => h.y))].sort((a, b) => a - b);
    const made = [];
    rows.forEach((y, level) => {
      for (const h of headers.filter((x) => x.y === y).sort((a, b) => a.x - b.x)) {
        const parent = level === 0 ? null : made.find((p) => p.level === level - 1 && p.x <= h.x + 0.5 && h.x + h.w <= p.x + p.w + 0.5);
        const p = { id: `p${made.length + 1}`, label: h.label || '', x: h.x, y: h.y, w: h.w, h: bottom - h.y, headerH: h.h, parent: parent ? parent.id : null, level };
        made.push(p);
      }
    });
    for (const p of made) { delete p.level; out.partitions.push(p); }
  }

  /**
   * Convert frankgdi/activity-diagram positioned JSON to our Diagram Model.
   * Returns { model, warnings }. Throws when the input is not that format.
   */
  function fromFrankModel(json) {
    if (!isFrankModel(json)) throw new Error('Not a frankgdi/activity-diagram positioned model (expected nodes[].type and edges[].from/to)');
    const warnings = [];
    const out = { version: 1, nodes: [], edges: [], regions: [], partitions: [], notes: [] };
    if (num(json.width) && json.width > 0) out.width = json.width;
    if (num(json.height) && json.height > 0) out.height = json.height;
    const exceptionPinOf = new Map();
    for (const n of json.nodes) {
      const kind = FOREIGN_KINDS[n.type];
      if (!kind) throw new Error(`Node ${n.id}: unknown type "${n.type}"`);
      const node = { id: String(n.id), kind, label: n.label || '', x: n.x, y: n.y };
      if (num(n.w) && num(n.h)) { node.w = n.w; node.h = n.h; }
      if (kind === 'raise' && !/^raise/i.test(node.label)) node.label = `raise ${node.label}`.trim(); // they draw «raiseException» in front
      if (n.condition) {
        if (kind === 'join') node.joinSpec = n.condition;
        else node.label = n.condition;
      }
      if (Array.isArray(n.pins) && n.pins.length) {
        node.pins = n.pins.map((p, i) => {
          const side = ['left', 'right', 'top', 'bottom'].includes(p.side) ? p.side : 'left';
          const pin = { id: `${node.id}.pin${i + 1}`, name: p.label || '', dir: side === 'right' || side === 'bottom' ? 'out' : 'in', side };
          if (num(p.offset)) pin.offset = p.offset;
          else if (n.pins.length > 1) pin.offset = (i - (n.pins.length - 1) / 2) * 18; // their default spread
          if (p.exception) { pin.role = 'exception'; pin.dir = 'in'; if (!exceptionPinOf.has(node.id)) exceptionPinOf.set(node.id, pin.id); }
          return pin;
        });
      }
      out.nodes.push(node);
    }
    json.edges.forEach((e, i) => {
      const kind = ['object', 'interrupt', 'exception'].includes(e.type) ? e.type : 'control';
      const edge = { id: `e${i + 1}`, kind, source: String(e.from), target: String(e.to) };
      if (Array.isArray(e.points) && e.points.length >= 2) edge.points = e.points.map((p) => [p[0], p[1]]);
      const label = (e.label || '').trim();
      if (label) {
        if ((kind === 'control' || kind === 'object') && /^\[.*\]$/.test(label)) edge.guard = label;
        else edge.label = label;
      }
      if (kind === 'exception' && exceptionPinOf.has(edge.target)) edge.targetPin = exceptionPinOf.get(edge.target);
      out.edges.push(edge);
    });
    (json.regions || []).forEach((r, i) => {
      const region = { id: `r${i + 1}`, kind: r.type === 'interruptible' ? 'interruptible' : 'structured', x: r.x, y: r.y, w: r.w, h: r.h };
      if (r.label) region.label = r.label;
      if (Array.isArray(r.members)) region.members = r.members.map(String);
      out.regions.push(region);
    });
    convertPartitions(json, out, warnings);
    if (Array.isArray(json.warnings)) for (const w of json.warnings) warnings.push(String(w));
    return { model: out, warnings };
  }

  /** Accept our Diagram Model as is, or convert a known foreign format. */
  function importModel(json) {
    if (isFrankModel(json)) return { format: 'frankgdi/activity-diagram', ...fromFrankModel(json) };
    return { format: 'pretty-activity-diagrams', model: json, warnings: [] };
  }

  AD.interop = { isFrankModel, fromFrankModel, importModel };
})(typeof globalThis !== 'undefined' ? globalThis : this);
