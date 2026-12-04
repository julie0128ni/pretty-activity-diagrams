/*
 * node-entry.js — load the renderer in Node.js (tests, command-line export).
 *   const AD = require('./src/node-entry.js');
 * The browser loads the same files with <script> tags in this order.
 */
'use strict';
const FILES = ['text', 'parser', 'symbols', 'model', 'geometry', 'builder', 'layout', 'renderer', 'api', 'interop'];
for (const f of FILES) require(`./${f}.js`);
module.exports = globalThis.PrettyAD;
module.exports.FILES = FILES;
