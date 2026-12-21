'use strict';
const N = 'NetworkingContentDelivery/', S = 'SecurityIdentityCompliance/', M = 'ManagementGovernance/';
const T = {
  tgw:[N+'TransitGateway','TransitGateway'], dx:[N+'DirectConnect','DirectConnect'], dxgw:[N+'DirectConnectGateway','DirectConnectGateway'],
  vpn:[N+'SitetoSiteVPN','SitetoSiteVPN'], vgw:[N+'VPCVPNGateway','VPCVPNGateway'], cgw:[N+'VPCCustomerGateway','VPCCustomerGateway'],
  gwlb:[N+'ElasticLoadBalancingGatewayLoadBalancer','ElasticLoadBalancingGatewayLoadBalancer'],
  alb:[N+'ElasticLoadBalancingApplicationLoadBalancer','ElasticLoadBalancingApplicationLoadBalancer'],
  nlb:[N+'ElasticLoadBalancingNetworkLoadBalancer','ElasticLoadBalancingNetworkLoadBalancer'],
  ga:[N+'GlobalAccelerator','GlobalAccelerator'], cf:[N+'CloudFront','CloudFront'], r53:[N+'Route53','Route53'],
  res:[N+'Route53Resolver','Route53Resolver'], hz:[N+'Route53HostedZone','Route53HostedZone'],
  vpce:[N+'VPCEndpoints','VPCEndpoints'], plink:[N+'PrivateLink','PrivateLink'], nat:[N+'VPCNATGateway','VPCNATGateway'],
  igw:[N+'VPCInternetGateway','VPCInternetGateway'], vpc:[N+'VirtualPrivateCloud','VirtualPrivateCloud'],
  peer:[N+'VPCPeeringConnection','VPCPeeringConnection'], cvpn:[N+'ClientVPN','ClientVPN'], apigw:['ApplicationIntegration/APIGateway','APIGateway'],
  tm:[N+'VPCTrafficMirroring','VPCTrafficMirroring'], fl:[N+'VPCFlowLogs','VPCFlowLogs'], ra:[N+'VPCReachabilityAnalyzer','VPCReachabilityAnalyzer'],
  nfw:[S+'NetworkFirewall','NetworkFirewall'], waf:[S+'WAF','WAF'], fm:[S+'FirewallManager','FirewallManager'], acm:[S+'CertificateManager','CertificateManager'],
  kms:[S+'KeyManagementService','KeyManagementService'],
  cfg:[M+'Config','Config'], cw:[M+'CloudWatch','CloudWatch'], cwl:[M+'CloudWatchLogs','CloudWatchLogs'], ssm:[M+'SystemsManager','SystemsManager'],
  auto:[M+'SystemsManagerAutomation','SystemsManagerAutomation'], sm:[M+'SystemsManagerSessionManager','SystemsManagerSessionManager'],
  cfn:[M+'CloudFormation','CloudFormation'], org:[M+'Organizations','Organizations'],
  ec2:['Compute/EC2','EC2'], lambda:['Compute/Lambda','Lambda'], s3:['Storage/SimpleStorageService','SimpleStorageService'],
  onp:['General/Officebuilding','Officebuilding'], users:['General/Users','Users'], user:['General/User','User'], inet:['General/Internet','Internet'],
  eks:['Containers/ElasticKubernetesService','ElasticKubernetesService'], ecs:['Containers/ElasticContainerService','ElasticContainerService'], fargate:['Containers/Fargate','Fargate'],
  asg:['Compute/EC2AutoScaling','EC2AutoScaling'], efs:['Storage/EFS','EFS'], ram:[S+'ResourceAccessManager','ResourceAccessManager'], ath:['Analytics/Athena','Athena'],
  os:['Analytics/OpenSearchService','OpenSearchService'], kin:['Analytics/Kinesis','Kinesis'], cwa:[M+'CloudWatchAlarm','CloudWatchAlarm'], efa:['Compute/ElasticFabricAdapter','ElasticFabricAdapter'],
  rtr:[N+'VPCRouter','VPCRouter'], elb:[N+'ElasticLoadBalancing','ElasticLoadBalancing'],
  srv:['General/Traditionalserver','Traditionalserver'], cli:['General/Client','Client'],
};
function diagram(nodes, edges) {
  const inc = new Set(), lines = [];
  nodes.forEach(s => {
    const [id, ty, ...r] = s.split('|'), label = r.join('|');
    if (T[ty]) { inc.add(T[ty][0]); lines.push(`${T[ty][1]}(${id}, "${label}", "")`); }
    else if (ty === 'box') lines.push(`rectangle "${label}" as ${id}`);
    else throw new Error('type? ' + ty);
  });
  const ids = new Set(nodes.map(s => s.split('|')[0]));
  const el = edges.map(e => {
    const m = /^(\w+)(<>|>)(\w+)(?::(.*))?$/.exec(e);
    if (!m) throw new Error('edge? ' + e);
    if (!ids.has(m[1]) || !ids.has(m[3])) throw new Error('edge node? ' + e);
    return `${m[1]} ${m[2] === '<>' ? '<-->' : '-->'} ${m[3]}${m[4] ? ' : ' + m[4] : ''}`;
  });
  return ['@startuml', '!include <awslib/AWSCommon>', ...[...inc].map(i => `!include <awslib/${i}>`), 'left to right direction', ...lines, ...el, '@enduml'].join('\n');
}
const out = [];
function Q(no, ch, multi, body, choices, ans, explain, nodes, edges) {
  if (ans.length !== multi) throw new Error('multi mismatch ' + no);
  out.push({ id: 'm-ans3-q' + String(no).padStart(2, '0'), chapter: ch, lead: multi === 1 ? '1つ選択してください。' : multi + 'つ選択してください。',
    body, choices, answer: ans, multi, explain, pages: '-', diagram: diagram(nodes, edges), _no: no });
}
module.exports = { Q, out, T, diagram };
