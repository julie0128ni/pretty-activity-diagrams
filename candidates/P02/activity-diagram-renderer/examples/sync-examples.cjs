// Optional development utility. Not required for opening index.html.
const fs = require('node:fs');
const path = require('node:path');
const order = ['sequence','alternative','parallel','fork-join','swimlanes','loop','object-flow','interrupt','accept','exceptions','special-actions','named-object-swimlanes'];
const data = order.map(name => JSON.parse(fs.readFileSync(path.join(__dirname, name + '.json'), 'utf8')));
fs.writeFileSync(path.join(__dirname,'examples.js'), "'use strict';\n// Offline mirror of the 12 JSON example files, in menu order.\nconst examples = " + JSON.stringify(data,null,2) + ';\n');
