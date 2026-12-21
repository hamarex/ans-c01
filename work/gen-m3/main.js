const fs=require('fs');const {out,diagram}=require('./dsl.js');
const CH={147:4,148:7,149:2,150:2,151:2,152:6,153:6,154:6,155:6,156:6,157:7,158:4,159:1,160:2,161:6,162:7,163:2,164:3,165:2,166:5,167:7,168:2,169:2,170:3,171:8,172:1,173:7,174:3,175:5,176:2,177:4,178:2,179:2,180:5,181:6,182:6,183:2,184:7,185:8,186:2,187:7,188:4,189:5,190:7,191:6,192:2,193:7,194:8,195:6,196:7,197:2,198:6,199:3,200:4,201:3,202:2,203:6,204:8,205:3,206:8,207:1,208:2,209:2,210:5,211:1,212:4,213:2,214:3,215:4,216:3,217:7,218:2,219:2};
const NM={1:'VPC設計・ルーティング',2:'ハイブリッド接続',3:'DNS (Route 53)',4:'ELB・CloudFront',5:'セキュリティ',6:'監視・ログ・トラブルシュート',7:'PrivateLink・エンドポイント・マルチアカウント',8:'自動化・性能・その他'};
const list=[];
const q=(no,body,choices,ans,explain,nodes,edges)=>{
 const n=no-146, ch=CH[no]; if(!ch) throw new Error('ch '+no);
 const multi=ans.length;
 list.push({id:'m-ans3-q'+String(n).padStart(2,'0'),chapter:'第'+ch+'章 '+NM[ch],lead:multi===1?'1つ選択してください。':multi+'つ選択してください。',body,choices,answer:ans,multi,explain,pages:'-',diagram:diagram(nodes,edges)});
};
['./p1','./p2','./p3'].forEach(p=>require(p)(q));
fs.writeFileSync('../mock-3.json',JSON.stringify({mock:{id:'m-ans3',unit:'ans',no:3,questions:list}},null,0).replace(/\{"id":"m-ans3-q/g,'\n{"id":"m-ans3-q'));
console.log(list.length);
