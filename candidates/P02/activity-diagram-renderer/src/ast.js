'use strict';
// AST terminal and chain constructors; the other node records are documented in README.
// Instructor's table (groupctl Q-1): 0 / ◉ = termination of the current flow, C / © = continuation;
// only the activityFinal attribute makes a termination an Activity Final (see Builder.afDepth).
const AST_TERMINALS = Object.freeze({'C':'continue','0':'flowFinal','◉':'flowFinal','©':'continue'});
function terminalAST(token){return {type:AST_TERMINALS[token]};}
function chainAST(op,branches,guards){return {type:op==='>>'?'sequence':op,branches,guards};}
