const fs=require('fs');const {plantumlUrl}=require('../lib');
const qs=JSON.parse(fs.readFileSync(__dirname+'/../mock-1.json','utf8')).mock.questions;
const {execSync}=require('child_process');
const only=process.argv[2]?process.argv[2].split(',').map(Number):null;
qs.forEach((q,i)=>{ if(only&&!only.includes(i+1))return;
 const u=plantumlUrl(q.diagram);
 let code;try{code=execSync(`curl -s -o /tmp/d${i+1}.svg -w "%{http_code}" "${u}"`,{timeout:60000}).toString();}catch(e){code='ERR'}
 const svg=fs.readFileSync('/tmp/d'+(i+1)+'.svg','utf8');
 const bad=code!=='200'||/Syntax Error|Cannot include|Error line/i.test(svg);
 if(bad)console.log(i+1,code);
});
console.log('done');
