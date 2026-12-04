/* app.js — browser controller for index.html (input, diagnostics, export). */
(function () {
  'use strict';
  const AD = window.PrettyAD;
  const $ = (id) => document.getElementById(id);
  let current = null;     // { svg element, model }
  let lastModel = null;   // model of the most recent successful drawing
  let mode = 'pa';

  const STAGES = {
    parse: { name: 'Parsing the process algebra', field: 'source' },
    json: { name: 'Reading the JSON', field: 'metadata' },
    build: { name: 'Building the activity structure', field: 'source' },
    layout: { name: 'Layout', field: 'source' },
    render: { name: 'Drawing the SVG', field: 'source' },
    model: { name: 'Checking the diagram model', field: 'model-json' }
  };

  function hintFor(message) {
    if (/alt/i.test(message)) return '(i1 . C) alt [approved, rejected] (i2 . C)';
    if (/fork|join/i.test(message)) return 'fork(i1 . C, i2 . C) >> join[ready] >> i3 . ◉';
    if (/loop/i.test(message)) return '(loop(1,3)[retry]: i1 . C) >> i2 . C';
    if (/catch|raise|exception/i.test(message)) return '([catch["PaymentError": i2 . C]]: i1 . raise["PaymentError"])';
    if (/partition|lane/i.test(message)) return '([swimlanes["A", "B"]]: ([inlane["A"]]: i1 . C) >> ([inlane["B"]]: i2 . C))';
    if (/parenthes/i.test(message)) return '(i1 . C) >> ((i2 . C) alt (i3 . C))';
    if (/followed by "\."/.test(message)) return 'i1 . i2 . C';
    return '';
  }

  // ---------- examples ----------
  function fillExamples() {
    const groups = new Map();
    AD.examples.forEach((ex, i) => {
      if (!groups.has(ex.category)) {
        const g = document.createElement('optgroup');
        g.label = ex.category;
        groups.set(ex.category, g);
        $('example').append(g);
      }
      const o = document.createElement('option');
      o.value = String(i);
      o.textContent = ex.name;
      groups.get(ex.category).append(o);
    });
  }

  function loadExample() {
    const ex = AD.examples[Number($('example').value)];
    $('source').value = ex.pa;
    $('metadata').value = JSON.stringify(ex.context || {}, null, 2);
    render();
  }

  // ---------- state ----------
  function clearDiagram() {
    current = null;
    $('canvas').replaceChildren();
    $('stats').textContent = '—';
    $('model-out').textContent = '';
    for (const id of ['export-svg', 'export-png', 'print']) $(id).disabled = true;
  }

  function clearDiagnostic() {
    for (const id of ['source', 'metadata', 'model-json']) $(id).removeAttribute('aria-invalid');
    $('diagnostic').hidden = true;
    $('diagnostic').replaceChildren();
  }

  function setStatus(text, state) {
    $('status').textContent = text;
    $('status').dataset.state = state;
  }

  function markDirty() {
    clearDiagram();
    clearDiagnostic();
    setStatus('Input changed — press Render (Ctrl+Enter) to draw the new diagram.', 'pending');
  }

  function showError(err, stageKey) {
    clearDiagram();
    clearDiagnostic();
    const stage = STAGES[stageKey] || STAGES.build;
    $(stage.field).setAttribute('aria-invalid', 'true');
    setStatus('✕ The diagram could not be drawn. The previous drawing was removed and export is disabled.', 'error');
    const panel = $('diagnostic');
    const add = (tag, text, cls) => { const n = document.createElement(tag); n.textContent = text; if (cls) n.className = cls; panel.append(n); return n; };
    add('h2', 'Cannot draw the diagram');
    add('p', `Stage: ${stage.name}`, 'stage');
    add('p', err.message, 'message');
    const hint = stageKey === 'json' ? '{"interactions": {"i1": "Receive Order"}}' : hintFor(err.message);
    if (hint) { add('p', 'Example of valid input:', 'small'); add('code', hint); }
    const go = add('button', 'Go to the field to fix');
    go.type = 'button';
    go.addEventListener('click', () => {
      const field = $(stage.field);
      field.focus();
      if (err.position != null && field.setSelectionRange) field.setSelectionRange(err.position, err.position + 1);
    });
    panel.hidden = false;
  }

  function show(model, svg, warnings) {
    current = { svg, model };
    lastModel = model;
    const counts = model.nodes.length + ' nodes · ' + model.edges.length + ' edges' +
      (model.partitions.length ? ' · ' + model.partitions.length + ' partitions' : '') +
      (model.regions.length ? ' · ' + model.regions.length + ' regions' : '');
    $('stats').textContent = counts;
    $('model-out').textContent = JSON.stringify(model, null, 2);
    for (const id of ['export-svg', 'export-png', 'print']) $(id).disabled = false;
    if (warnings.length) setStatus('✓ Drawn, with notes:\n• ' + warnings.join('\n• '), 'warning');
    else setStatus('✓ Drawn.', 'success');
  }

  // ---------- rendering ----------
  function render() {
    clearDiagram();
    clearDiagnostic();
    if (mode === 'model') return renderModel();
    const source = $('source').value;
    let context;
    try {
      context = JSON.parse($('metadata').value.trim() || '{}');
      if (!context || typeof context !== 'object' || Array.isArray(context)) throw new Error('The definitions must be a JSON object, e.g. {"interactions": {"i1": "Receive Order"}}');
    } catch (err) {
      return showError(err, 'json');
    }
    try {
      const result = AD.renderFromProcessAlgebra(source, context, $('canvas'), { title: 'Activity diagram' });
      show(result.model, result.svg, result.warnings);
    } catch (err) {
      const stage = err.stage === 'build' && /definition|interaction|pin|objectFlows|notes|kind/i.test(err.message) ? 'json' : err.stage;
      showError(err, stage || 'build');
    }
  }

  function renderModel() {
    let model;
    try {
      model = JSON.parse($('model-json').value);
    } catch (err) {
      return showError(err, 'model');
    }
    try {
      // Positioned JSON from another group's renderer is converted first (src/interop.js).
      const imported = AD.interop.importModel(model);
      const notes = imported.format === 'pretty-activity-diagrams' ? [] : ['Converted from ' + imported.format + ' positioned JSON', ...imported.warnings];
      const svg = AD.renderActivityDiagram(imported.model, $('canvas'), { title: 'Activity diagram' });
      show(AD.renderer.complete(imported.model), svg, notes);
    } catch (err) {
      showError(err, 'model');
    }
  }

  // ---------- export ----------
  function download(blob, name) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = name; a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  function svgMarkup() { return '<?xml version="1.0" encoding="UTF-8"?>\n' + new XMLSerializer().serializeToString(current.svg); }

  function exportPNG() {
    const img = new Image();
    const scale = 2;
    img.onload = () => {
      const c = document.createElement('canvas');
      c.width = current.svg.width.baseVal.value * scale;
      c.height = current.svg.height.baseVal.value * scale;
      const g = c.getContext('2d');
      g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height);
      g.drawImage(img, 0, 0, c.width, c.height);
      c.toBlob((blob) => download(blob, 'activity-diagram.png'), 'image/png');
    };
    img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svgMarkup());
  }

  // ---------- events ----------
  function setMode(next) {
    mode = next;
    $('mode-pa').setAttribute('aria-selected', String(next === 'pa'));
    $('mode-model').setAttribute('aria-selected', String(next === 'model'));
    $('pa-inputs').hidden = next !== 'pa';
    $('model-inputs').hidden = next !== 'model';
    $('reset').hidden = next !== 'pa';
    if (next === 'model' && !$('model-json').value.trim()) $('model-json').value = JSON.stringify(AD.examples.sampleModel, null, 2);
    markDirty();
  }

  fillExamples();
  const foreign = AD.foreignModels || {};
  if (Object.keys(foreign).length) {
    const group = document.createElement('optgroup');
    group.label = 'frankgdi/activity-diagram (converted)';
    for (const [key, f] of Object.entries(foreign)) group.append(new Option(f.name, key));
    $('model-sample').append(group);
  }
  $('model-sample').addEventListener('change', () => {
    const key = $('model-sample').value;
    $('model-json').value = JSON.stringify(key ? foreign[key].model : AD.examples.sampleModel, null, 2);
    markDirty();
  });
  $('example').addEventListener('change', loadExample);
  $('reset').addEventListener('click', loadExample);
  $('render').addEventListener('click', render);
  $('mode-pa').addEventListener('click', () => setMode('pa'));
  $('mode-model').addEventListener('click', () => setMode('model'));
  $('copy-model').addEventListener('click', () => {
    if (!lastModel) return;
    $('model-json').value = JSON.stringify(lastModel, null, 2);
    markDirty();
  });
  for (const id of ['source', 'metadata', 'model-json']) {
    $(id).addEventListener('input', markDirty);
    $(id).addEventListener('keydown', (e) => { if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') { e.preventDefault(); render(); } });
  }
  $('export-svg').addEventListener('click', () => current && download(new Blob([svgMarkup()], { type: 'image/svg+xml' }), 'activity-diagram.svg'));
  $('export-png').addEventListener('click', () => current && exportPNG());
  $('print').addEventListener('click', () => window.print());
  loadExample();
})();
