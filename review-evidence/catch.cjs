const path=require("path")
const ad=require(path.resolve(process.argv[2],"final-app/src/node-entry.js"))
for(const handler of ["0","C"]){
 const pa='([catch["E": i3 . '+handler+']]: i1 . 0) >> i2 . C'
 try{console.log(handler,ad.renderFromProcessAlgebra(pa).model.nodes.map(n=>n.label))}catch(e){console.log(handler,e.message)}
}
