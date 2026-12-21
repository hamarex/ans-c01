const fs=require('fs');const {out}=require('./lib');
require('./p1');require('./p2');require('./p3');
out.sort((a,b)=>a._no-b._no);
const qs=out.map(({_no,...q})=>q);
fs.writeFileSync(__dirname+'/../mock-1.json',JSON.stringify({mock:{id:'m-ans1',unit:'ans',no:1,questions:qs}},null,0).replace(/\},\{"id"/g,'},\n{"id"'));
console.log(qs.length);
