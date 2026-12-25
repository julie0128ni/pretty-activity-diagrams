const path=require('path')
const ad=require(path.resolve(process.argv[2],'final-app/src/node-entry.js'))
console.log(JSON.stringify(ad.text.wrapText('\u{20000}A',8,10)))
