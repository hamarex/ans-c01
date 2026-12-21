// usage: node chk.js Cat/Name:Macro ... ; prints OK/BAD per icon via plantuml.com
const {plantumlUrl}=require("../lib.js");const {execSync}=require("child_process");
for(const a of process.argv.slice(2)){const [p,m]=a.split(":");
 const s=`@startuml\n!include <awslib/AWSCommon>\n!include <awslib/${p}>\n${m}(x,"t","")\n@enduml`;
 const svg=execSync(`curl -s -m 40 "${plantumlUrl(s)}"`,{maxBuffer:1e7}).toString();
 console.log(/cannot include|Syntax Error|Some error/i.test(svg)||!/<g/.test(svg)?"BAD ":"OK  ",a);}
