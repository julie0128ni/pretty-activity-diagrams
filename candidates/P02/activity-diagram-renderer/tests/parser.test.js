'use strict';
const checks=[];
function check(group,name,fn){try{fn();checks.push({group,name,ok:true})}catch(e){checks.push({group,name,ok:false,error:e.message})}}
function assert(value,msg){if(!value)throw Error(msg)}
function rejects(fn){let failed=false;try{fn()}catch(e){failed=true}assert(failed,'預期拒絕，但成功執行')}
const parsePA=s=>new Parser(s).parse();
for(const e of examples)check('Parser',e.name,()=>assert(parsePA(e.pa).type,'AST 無 type'));
check('Parser','terminal AST',()=>{for(const [token,type] of Object.entries(AST_TERMINALS))assert(parsePA(token).type===type,token)});
check('Parser','重複 interaction',()=>{const a=parsePA('i1 . i1 . C');assert(a.id==='i1'&&a.next.id==='i1'&&a.next.next.type==='continue','AST 不正確')});
for(const s of ['i1 .','i1 >> i2','fork(i1 . C)','fork()','(i1 . C) alt','(i1 . C) alt[a] (i2 . C)','raise[Error]','([catch["Error":]]: i1 . ◉)','([swimlanes[]]: i1 . ◉)','(loop(5,2): i1 . C)'])check('Parser','非法：'+s,()=>rejects(()=>parsePA(s)));
