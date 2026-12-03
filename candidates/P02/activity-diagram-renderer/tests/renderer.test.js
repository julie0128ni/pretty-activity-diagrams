'use strict';
for(const e of allCases)check('Renderer',e.name,()=>{const f=buildCase(e),svg=renderGraph(f);assert(svg.localName==='svg','沒有 SVG');assert(svg.querySelectorAll('[data-id]').length===f.nodes.length,'節點數量不符');assert(svg.querySelectorAll('[data-source][data-target]').length===f.edges.length,'連線數量不符');assert(!/NaN|Infinity/.test(svg.getAttribute('viewBox')),'無效 viewBox');assert(!Array.from(svg.querySelectorAll('path')).some(p=>/NaN|Infinity/.test(p.getAttribute('d')||'')),'無效路徑');});
check('Renderer','Object Flow 接到 Pin',()=>{const svg=renderGraph(buildCase(examples[6]));assert(svg.querySelector('[data-source-pin]'),'缺少 output pin 連線');assert(svg.querySelector('[data-target-pin]'),'缺少 input pin 連線')});
check('Renderer','Exception input',()=>assert(renderGraph(buildCase(examples[9])).querySelector('[data-exception-input]'),'沒有例外輸入'));
check('Renderer','Join spec',()=>assert(renderGraph(buildCase(examples[3])).textContent.includes('{joinSpec = allReady}'),'缺少 join spec'));
window.testResults=checks;
const pass=checks.filter(c=>c.ok).length;
document.getElementById('results').textContent=`${pass}/${checks.length} 通過\n\n`+checks.map(c=>`${c.ok?'PASS':'FAIL'} | ${c.group} | ${c.name}${c.error?' | '+c.error:''}`).join('\n');
