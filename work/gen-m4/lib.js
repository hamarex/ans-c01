'use strict';
const N='NetworkingContentDelivery/',S='SecurityIdentityCompliance/',M='ManagementGovernance/',A='ApplicationIntegration/';
const T={
 tgw:[N+'TransitGateway','TransitGateway'],dx:[N+'DirectConnect','DirectConnect'],dxgw:[N+'DirectConnectGateway','DirectConnectGateway'],
 vpn:[N+'SitetoSiteVPN','SitetoSiteVPN'],vgw:[N+'VPCVPNGateway','VPCVPNGateway'],cgw:[N+'VPCCustomerGateway','VPCCustomerGateway'],
 gwlb:[N+'ElasticLoadBalancingGatewayLoadBalancer','ElasticLoadBalancingGatewayLoadBalancer'],
 alb:[N+'ElasticLoadBalancingApplicationLoadBalancer','ElasticLoadBalancingApplicationLoadBalancer'],
 nlb:[N+'ElasticLoadBalancingNetworkLoadBalancer','ElasticLoadBalancingNetworkLoadBalancer'],
 ga:[N+'GlobalAccelerator','GlobalAccelerator'],cf:[N+'CloudFront','CloudFront'],r53:[N+'Route53','Route53'],
 res:[N+'Route53Resolver','Route53Resolver'],hz:[N+'Route53HostedZone','Route53HostedZone'],
 vpce:[N+'VPCEndpoints','VPCEndpoints'],plink:[N+'PrivateLink','PrivateLink'],nat:[N+'VPCNATGateway','VPCNATGateway'],
 igw:[N+'VPCInternetGateway','VPCInternetGateway'],vpc:[N+'VirtualPrivateCloud','VirtualPrivateCloud'],
 peer:[N+'VPCPeeringConnection','VPCPeeringConnection'],cvpn:[N+'ClientVPN','ClientVPN'],
 tm:[N+'VPCTrafficMirroring','VPCTrafficMirroring'],fl:[N+'VPCFlowLogs','VPCFlowLogs'],
 cwan:[N+'CloudWAN','CloudWAN'],
 nfw:[S+'NetworkFirewall','NetworkFirewall'],waf:[S+'WAF','WAF'],acm:[S+'CertificateManager','CertificateManager'],
 kms:[S+'KeyManagementService','KeyManagementService'],gd:[S+'GuardDuty','GuardDuty'],ram:[S+'ResourceAccessManager','ResourceAccessManager'],
 cw:[M+'CloudWatch','CloudWatch'],cwl:[M+'CloudWatchLogs','CloudWatchLogs'],ssm:[M+'SystemsManager','SystemsManager'],
 cfn:[M+'CloudFormation','CloudFormation'],org:[M+'Organizations','Organizations'],ct:[M+'ControlTower','ControlTower'],
 eb:[A+'EventBridge','EventBridge'],sqs:[A+'SimpleQueueService','SimpleQueueService'],sns:[A+'SimpleNotificationService','SimpleNotificationService'],
 ec2:['Compute/EC2','EC2'],asg:['Compute/EC2AutoScaling','EC2AutoScaling'],lambda:['Compute/Lambda','Lambda'],s3:['Storage/SimpleStorageService','SimpleStorageService'],
 ws:['EndUserComputing/WorkSpaces','WorkSpaces'],eks:['Containers/ElasticKubernetesService','ElasticKubernetesService'],
 onp:['General/Officebuilding','Officebuilding'],users:['General/Users','Users'],inet:['General/Internet','Internet'],
};
function diagram(nodes,edges){
 const inc=new Set(),lines=[];
 nodes.forEach(s=>{const [id,ty,...r]=s.split('|'),label=r.join('|').replace(/\(/g,'（').replace(/\)/g,'）');
  if(T[ty]){inc.add(T[ty][0]);lines.push(`${T[ty][1]}(${id}, "${label}", "")`);}
  else if(ty==='box')lines.push(`rectangle "${label}" as ${id}`);else throw new Error('type? '+ty);});
 const ids=new Set(nodes.map(s=>s.split('|')[0]));
 const el=edges.map(e=>{const m=/^(\w+)(<>|>)(\w+)(?::(.*))?$/.exec(e);if(!m)throw new Error('edge? '+e);
  if(!ids.has(m[1])||!ids.has(m[3]))throw new Error('edge node? '+e);
  return `${m[1]} ${m[2]==='<>'?'<-->':'-->'} ${m[3]}${m[4]?' : '+m[4]:''}`;});
 return ['@startuml','!include <awslib/AWSCommon>',...[...inc].map(i=>`!include <awslib/${i}>`),'left to right direction',...lines,...el,'@enduml'].join('\n');
}
const out=[];
// correct: 正解文配列, wrong: 不正解文配列, pos: 正解の位置(1始まり、correctと同順)
function Q(no,ch,body,correct,wrong,pos,explain,nodes,edges){
 const n=correct.length+wrong.length,multi=correct.length;
 if(pos.length!==multi)throw new Error('pos '+no);
 if(multi===1&&n!==4||multi===2&&n!==5||multi===3&&n!==6)throw new Error('count '+no+' '+n);
 const choices=new Array(n);const w=[...wrong];
 correct.forEach((c,i)=>{if(choices[pos[i]-1])throw new Error('pos dup '+no);choices[pos[i]-1]=c;});
 for(let i=0;i<n;i++)if(!choices[i])choices[i]=w.shift();
 out.push({id:'m-ans4-q'+String(no-219).padStart(2,'0'),chapter:ch,lead:multi===1?'1つ選択してください。':multi+'つ選択してください。',body,choices,
  answer:[...pos].sort((a,b)=>a-b),multi,explain,pages:'-',diagram:diagram(nodes,edges),_no:no});
}
module.exports={Q,out};
