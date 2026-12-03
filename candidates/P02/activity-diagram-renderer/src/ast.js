'use strict';
// AST terminal and chain constructors; the other node records are documented in README.
const AST_TERMINALS = Object.freeze({'C':'continue','0':'flowFinal','◉':'activityFinal','©':'unresolved'});
function terminalAST(token){return {type:AST_TERMINALS[token]};}
function chainAST(op,branches,guards){return {type:op==='>>'?'sequence':op,branches,guards};}
