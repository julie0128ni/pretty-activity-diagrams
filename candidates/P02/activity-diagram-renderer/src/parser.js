'use strict';
class Parser{
 constructor(src){this.src=src;this.ts=tokenize(src);this.k=0;this.depth=0;}
 peek(){return this.ts[this.k]?.v??'<EOF>'} at(x){return this.peek()===x} take(){if(this.k>=this.ts.length)this.err('非預期的輸入結尾');return this.ts[this.k++].v} eat(x){if(this.at(x)){this.k++;return true}return false} expect(x){if(!this.eat(x))this.err('預期 '+x+'，但讀到 '+this.peek())} err(m){throw new Error(m+'（字元 '+((this.ts[this.k]?.p??this.src.length)+1)+'）')}
 name(){const v=this.take();if(!v.startsWith('"'))this.err('名稱必須使用雙引號');try{return JSON.parse(v)}catch{this.err('無效的引號字串')}} ident(){const v=this.take();if(!/^[A-Za-z_]\w*$/.test(v))this.err('需要識別字');return v}
 // Read a bracketed condition, preserving the text and nested delimiters.
 bracket(){this.expect('[');const start=this.ts[this.k]?.p??this.src.length;const stack=['['];while(this.k<this.ts.length){const t=this.ts[this.k++];if(['[','(','{'].includes(t.v))stack.push(t.v);else if([']',')','}'].includes(t.v)){const open=stack.pop();if(({ '[':']','(':')','{':'}' })[open]!==t.v)this.err('條件括號不匹配');if(!stack.length)return this.src.slice(start,t.p).trim()}}this.err('未關閉的條件')}
 parse(){if(!this.ts.length)this.err('請輸入程序代數');const a=this.expr();if(!this.at('<EOF>'))this.err('無法解析 '+this.peek()+'；不同 chain 運算子請使用括號');return a}
 expr(){if(++this.depth>100)this.err('巢狀深度過大');const first=this.s();let out=first;const op=this.peek();if(['>>','alt','par'].includes(op)){const branches=[first];let guards=[];this.take();if(op==='alt'&&this.at('[')){guards=splitTop(this.bracket());if(guards.length!==2||guards.some(x=>!x))this.err('alt 需要兩個條件')}branches.push(this.s());while(this.eat(op))branches.push(this.s());out=chainAST(op,branches,guards);}this.depth--;return out}
 s(){const t=this.peek();if(['C','0','◉','©'].includes(t)){this.take();return terminalAST(t)}
 if(this.eat('(')){if(this.eat('[')){const attrs=[];if(!this.at(']')){attrs.push(this.attr());while(this.eat(','))attrs.push(this.attr())}this.expect(']');this.expect(':');const body=this.expr();this.expect(')');return{type:'group',attrs,body}}
 if(this.eat('loop')){let bounds='',cond='';if(this.eat('(')){let vals=[this.take()];if(this.eat(','))vals.push(this.take());if(vals.some(x=>!/^\d+$/.test(x)))this.err('loop 次數需為非負整數');if(vals.length===2&&Number(vals[0])>Number(vals[1]))this.err('loop 下限大於上限');this.expect(')');bounds=vals.join(', ')}if(this.at('['))cond=this.bracket();this.expect(':');const body=this.expr();this.expect(')');return{type:'loop',cond,bounds,body}}
 const body=this.expr();this.expect(')');return body}
 if(this.eat('ref'))return{type:'ref',name:this.ident()};if(this.eat('raise')){this.expect('[');const name=this.name();this.expect(']');return{type:'raise',name}}
 if(this.eat('fork')){this.expect('(');const branches=[this.expr()];this.expect(',');branches.push(this.expr());while(this.eat(','))branches.push(this.expr());this.expect(')');return{type:'fork',branches}}
 if(this.eat('join'))return{type:'join',cond:this.at('[')?this.bracket():''};
 if(['pseudo','entry','exit','do','neg','critical','opt','break','assert','ignore','consider','seq'].includes(t))this.err('不支援此 SD/SMD 語法 '+t);
 const id=this.ident();if(this.at('seq'))this.err('seq 是循序圖弱循序語法，本組不支援');if(!this.eat('.')&&!this.eat('strict'))this.err('互動 '+id+' 後應接 . 或 strict');return{type:'prefix',id,next:this.s()};}
 attr(){const kind=this.take();if(kind==='activityFinal')return{kind};if(['swimlanes','inlane','notinlane'].includes(kind)){this.expect('[');let group='',names=[];if(kind==='swimlanes'&&this.eat('object')){this.expect(']');return{kind,group,names,object:true}}let n=this.name();if(this.eat(':')){group=n;if(kind==='swimlanes'&&this.eat('object')){this.expect(']');return{kind,group,names,object:true}}n=this.name()}names.push(n);while(this.eat(','))names.push(this.name());this.expect(']');return{kind,group,names}}
 if(['interrupt','accept','catch'].includes(kind)){this.expect('[');const handlers=[];do{const event=kind==='catch'?this.name():this.ident();this.expect(':');handlers.push({event,body:this.expr()})}while(this.eat(','));this.expect(']');return{kind,handlers}}
 this.err('不支援的活動圖 attribute '+kind)}
}
