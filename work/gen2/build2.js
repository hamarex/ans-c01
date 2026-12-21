const fs=require('fs');
const notes=require('/Users/hiroshi.ohama/develop/ans-c01/source/notes-2.json');
const all=[].concat(require('./p1'),require('./p2'),require('./p3'));
const qs=all.sort((a,b)=>a.no-b.no).map(q=>{const n=notes.find(x=>x.no===q.no);
 if(n.chapter!==q.ch)console.error('ch mismatch',q.no);
 const m=q.answer.length;
 return {id:'m-ans2-q'+String(q.no-73).padStart(2,'0'),chapter:q.ch,lead:m>1?m+'つ選択してください。':'1つ選択してください。',body:q.body,choices:q.choices,answer:q.answer,multi:m,explain:q.explain,pages:q.pages,diagram:q.dg}});
fs.writeFileSync('/Users/hiroshi.ohama/develop/ans-c01/work/mock-2.json',JSON.stringify({mock:{id:'m-ans2',unit:'ans',no:2,questions:qs}}));
console.log(qs.length, qs.map(q=>q.id).join(' ').slice(0,60));
