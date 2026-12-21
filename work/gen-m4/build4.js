const fs=require('fs');const {out}=require('./lib');require('./p1');require('./p2');
out.sort((a,b)=>a._no-b._no);
out.forEach(q=>delete q._no);
fs.writeFileSync('/Users/hiroshi.ohama/develop/ans-c01/work/mock-4.json',JSON.stringify({mock:{id:'m-ans4',unit:'ans',no:4,questions:out}},null,1));
console.log(out.length);
