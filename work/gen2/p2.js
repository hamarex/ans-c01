const {d}=require('./lib');
const Q=(no,ch,body,choices,answer,explain,pages,dg)=>({no,ch,body,choices,answer,explain,pages,dg:d(dg)});
module.exports=[
Q(92,5,"AWS Network Firewallで、全フローの記録と、ALERT/DROPされた通信の詳細を取得したい。どう設定するか。",
["ステートレスエンジンのログのみ有効化する","CloudTrailのデータイベントを有効化する","ファイアウォールのロギング設定でFLOWログとALERTログを有効にし、S3/CloudWatch Logs/Firehoseへ出力する","VPCフローログをファイアウォールサブネットに設定する"],[3],
"Network Firewallのロギングはステートフルエンジン由来のFLOWログ(全フロー)とALERTログ(アラート/ドロップ等の詳細)を、S3・CloudWatch Logs・Data Firehoseへ送れる。\nA: ステートレスエンジンはパケットログを出さない。\nB: CloudTrailはAPI操作の記録。\nD: フローログではルール一致やDROP理由は分からない。","第5章 Network Firewall ロギング",
`rectangle "Network Firewall\\nstateful engine" as nfw
SimpleStorageService(s3,"S3","FLOW log")
CloudWatch(cw,"CloudWatch Logs","ALERT log")
nfw --> s3
nfw --> cw`),
Q(93,3,"オンプレミスのクライアントから、VPC内アプリへプライベートなドメイン名で、インターネットに公開せずにアクセスさせたい。どう構成するか。",
["パブリックホストゾーンにプライベートIPのAレコードを作成する","オンプレ側のhostsファイルに登録する","Route 53プライベートホストゾーンとResolverインバウンドエンドポイントを作成し、オンプレDNSで条件付き転送する","Resolverアウトバウンドエンドポイントを作成する"],[3],
"オンプレ→AWSの名前解決はインバウンドエンドポイントに対し、オンプレDNSからドメイン単位で条件付き転送する。\nA: インターネットに公開される。\nB: 運用性・拡張性に欠ける。\nD: アウトバウンドはAWS→オンプレ方向。","第3章 Resolverエンドポイント",
`rectangle "On-prem DNS\\nconditional forward" as dns
rectangle "Resolver inbound endpoint" as ie
Route53(phz,"Private hosted zone","")
dns --> ie : via DX/VPN
ie --> phz`),
Q(94,6,"TGW経由で、新設VPCのWindowsサーバーが別VPCのドメインコントローラーに通信できない。原因調査として適切なものを2つ選択してください。",
["Network Managerのルートアナライザーで両VPC間のTGW経路を確認する","Route 53 Resolverのクエリログを有効にする","CloudTrailでTGW作成者を確認する","VPCフローログで実際の通信がACCEPT/REJECTされているか確認する","Cost Explorerでデータ転送量を確認する"],[1,4],
"ルートアナライザーでTGWルートテーブル/VPCルートの到達性を検証し、フローログでSG/NACLによるACCEPT/REJECTを確認する。\nB: 名前解決ではなくIP疎通の問題。\nC: 作成者は原因ではない。\nE: 疎通可否は分からない。","第6章 Network Manager",
`EC2(win,"Windows server","new VPC")
TransitGateway(tgw,"TGW","Route Analyzer")
EC2(dc,"Domain controller","")
CloudWatch(fl,"Flow logs","")
win --> tgw
tgw --> dc
win ..> fl`),
Q(95,4,"DNS名前解決ができないIoTデバイスがAWSに接続する。接続先を低コストで用意したい。どうするか。",
["Route 53エイリアスレコードを設定する","NLBにElastic IPをアタッチして多数のAZに展開する","CloudFrontを設置する","Global Acceleratorで固定IPを取得し、NLB(Auto Scalingグループ)をエンドポイントにする"],[4],
"Global Acceleratorは固定anycast IPを提供し、デバイスはIP直指定で接続できる。ターゲットはNLB。\nA: DNS解決が前提。\nB: 単一リージョン内で低遅延/グローバル到達に不向き、運用も重い。\nC: CloudFrontはHTTP(S)中心でIP直接接続用ではない。","第4章 Global Accelerator",
`rectangle "IoT device" as iot
GlobalAccelerator(ga,"Global Accelerator","static IP")
ElasticLoadBalancing(nlb,"NLB","")
EC2(asg,"EC2 Auto Scaling","")
iot --> ga
ga --> nlb
nlb --> asg`),
Q(96,8,"デュアルスタックのNLBを経由したIPv6クライアントのリクエストが、バックエンドEC2に届かない(応答できない)。原因として最も可能性が高いものはどれか。",
["NLBにセキュリティグループが無い","EC2サブネットのルートテーブルに、::/0をIGWへ向けるIPv6ルートが無い","NLBがIPv6をサポートしない","EC2のEBSが暗号化されていない"],[2],
"インスタンスターゲットではクライアントIPが保持され、EC2は直接IPv6クライアントへ応答するため、サブネットに::/0→IGWのルートが必要。\nA: セキュリティグループなしでもNLB自体は動作し、原因の中心ではない。\nC: NLBはデュアルスタックに対応。\nD: 無関係。","第8章 IPv6 / NLB",
`rectangle "IPv6 client" as c
ElasticLoadBalancing(nlb,"Dual-stack NLB","")
EC2(ec2,"EC2","route ::/0 -> IGW")
VPCInternetGateway(igw,"IGW","")
c --> nlb
nlb --> ec2
ec2 --> igw : reply`),
Q(97,3,"世界各地のIoTデバイスからのデータを、最短時間でAWSに到達させ、障害時には別リージョンへ切り替えたい。どうするか。",
["地理的位置情報ルーティングのみを使用する","Route 53のレイテンシーベースルーティングを使い、ターゲットの正常性評価(またはヘルスチェック)を有効にする","加重ルーティングを使用する","シンプルルーティングで全エンドポイントを列挙する"],[2],
"レイテンシーベースルーティングで最寄り(低遅延)のリージョンへ誘導し、ヘルスチェック/正常性評価で異常なエンドポイントを除外してフェイルオーバーする。\nA: 位置ベースで遅延最小にならない。\nC: 比率配分で遅延は考慮しない。\nD: ランダム返却で最短にならない。","第3章 Route 53ルーティング",
`rectangle "IoT devices" as iot
Route53(r53,"Route 53\\nlatency + health","")
ElasticLoadBalancing(e1,"Endpoint Region A","")
ElasticLoadBalancing(e2,"Endpoint Region B","")
iot --> r53
r53 --> e1
r53 --> e2`),
Q(98,5,"CloudFrontディストリビューションに関連付けたAWS WAFが検知・ブロックした攻撃の内容を、Athenaで分析したい。どうするか。",
["オリジンALBのアクセスログをS3に出力する","VPCフローログをS3に出力する","CloudTrailでWAFのデータイベントを記録する","WAFのロギングを有効にして、S3(またはKinesis Data Firehose経由のS3)に出力し、Athenaでクエリする"],[4],
"WAFのロギングは、マッチしたルールやアクション、リクエスト詳細を含むWebACLログをS3/Firehose/CloudWatch Logsに出力できる。S3出力ならAthenaで分析できる。\nA: ALBログにはWAFのルール判定が含まれず、ブロックされた要求はオリジンに届かない。\nB: L7情報が無い。\nC: WAFの検知結果は記録されない。","第5章 AWS WAF ロギング",
`CloudFront(cf,"CloudFront","")
WAF(waf,"WAF Web ACL","logging")
SimpleStorageService(s3,"S3","WAF logs")
Athena(ath,"Athena","")
cf --> waf
waf --> s3
ath --> s3`),
Q(99,6,"セキュリティグループが変更されるたびに、インターネットからEC2への443番ポートの到達性を自動で検証し、到達できなければ通知したい。どう構成するか。",
["VPCフローログをCloudWatchアラームにする","毎日手動でReachability Analyzerを実行する","SG変更をEventBridgeで検知してLambdaを起動し、Reachability Analyzerの分析を実行して、到達不可ならSNSで通知する","AWS ConfigのマネージドルールでSG変更を検出する"],[3],
"EventBridge(SG変更のAPI/Config変更イベント)→LambdaでReachability Analyzerのパス(IGW→EC2:443)を分析し、結果がnot reachableならSNS通知する。\nA: 実通信が無ければ判定できず、事前検証ではない。\nB: 自動化でない。\nD: Configは設定の準拠判定で到達性の検証は行わない。","第6章 Reachability Analyzer",
`EventBridge(eb,"EventBridge","SG change")
Lambda(fn,"Lambda","start analysis")
rectangle "Reachability Analyzer\\nIGW -> EC2:443" as ra
SimpleNotificationService(sns,"SNS","not reachable")
eb --> fn
fn --> ra
ra --> sns`),
Q(100,8,"オンプレミスのテープバックアップをAWS Storage Gateway(テープゲートウェイ)に置き換える初期テストを、最小コストで始めたい。ネットワークはどうするか。",
["既存のインターネット接続を使う","Direct Connectを新規契約する","Site-to-Site VPNに加えDirect Connectを使う","Snowball Edgeを常時接続する"],[1],
"テープゲートウェイはインターネット経由でも接続でき、初期検証に専用線は不要。\nB,C: 初期テストには時間もコストも過大。\nD: 目的に合わない。","第8章 Storage Gateway",
`rectangle "On-prem backup software" as bk
rectangle "Tape Gateway" as tg
SimpleStorageService(s3,"S3 / Glacier","")
bk --> tg : iSCSI VTL
tg --> s3 : Internet (HTTPS)`),
Q(101,7,"多数のBUのVPCが、中央の共有サービスVPCのデータを安全かつ拡張性高く利用したい。どうするか。",
["全VPCをVPCピアリングで接続する","共有サービスVPCにパブリックIPを付ける","共有サービスをNLBの背後に置いてPrivateLinkのエンドポイントサービスとして公開し、各VPCにインターフェイスエンドポイントを作成する","全VPCのCIDRを同一にしてルーティングする"],[3],
"PrivateLinkは一方向のサービス公開で、CIDR重複でも利用でき、数多くのVPCにスケールする。\nA: メッシュ管理が複雑でCIDR重複不可。\nB: 公開は安全でない。\nD: ルーティングできない。","第7章 PrivateLink",
`rectangle "Shared services VPC" as sv
ElasticLoadBalancing(nlb,"NLB","Endpoint service")
VPCEndpoints(e1,"Interface endpoint","BU-A VPC")
VPCEndpoints(e2,"Interface endpoint","BU-B VPC")
sv --> nlb
e1 --> nlb : PrivateLink
e2 --> nlb : PrivateLink`),
Q(102,6,"EC2から発信するTCP通信のIP、ポート、およびペイロード先頭8バイトを、運用を増やさず収集・分析したい。ミラーリングの設定として適切なのはどれか。",
["ミラーセッションのソースをEC2のENI(Nitro)にし、ターゲットのエージェントからCloudWatch Logsに転送して分析する","ミラーのソースにNATゲートウェイのENIを指定する","ミラーのソースにサブネットを指定する","VPCフローログのフィールドにpayloadを追加する"],[1],
"ミラーのソースはNitroインスタンスのENIで、フィルターとパケット長指定で先頭部分のみ取得できる。\nB: NAT GWは非対応。\nC: サブネットはソースにできない。\nD: payloadフィールドは存在しない。","第6章 トラフィックミラーリング",
`EC2(src,"Nitro EC2","mirror source ENI")
EC2(tgt,"Collector","")
CloudWatch(cw,"CloudWatch Logs Insights","")
src --> tgt : mirror (VXLAN)
tgt --> cw`),
Q(103,5,"S3のIPアドレス範囲(JSON)をセキュリティグループの送信ルールに登録していたが、IP変更でタイムアウトが発生する。最小の労力で追従させるには?",
["Lambdaで定期的にJSONを取得してSGを更新する","S3のマネージドプレフィックスリストをSGの送信先に指定する","全宛先0.0.0.0/0を許可する","NATゲートウェイを使う"],[2],
"S3のAWSマネージドプレフィックスリスト(com.amazonaws.region.s3)は自動更新されるため、SGで参照すれば運用不要。\nA: 自前運用が必要。\nC: 最小権限に反する。\nD: IPの問題解決にならない。","第5章 マネージドプレフィックスリスト",
`EC2(ec2,"EC2","SG egress")
rectangle "Managed prefix list\\ncom.amazonaws.region.s3" as pl
SimpleStorageService(s3,"S3","")
ec2 --> pl
pl --> s3`),
Q(104,2,"5Gbpsと2GbpsのDirect Connect接続がある。通常は5Gbpsを使い、障害時のみ2Gbpsに切り替えたい(AWS→オンプレ方向)。どうするか。",
["2Gbps側からAWSへ広告するルートにAS_PATHをプリペンドする","5Gbps側にAS_PATHをプリペンドする","両接続で同じ広告にしてECMPにする","2Gbps側に高いローカルプリファレンスコミュニティを付ける"],[1],
"AS_PATHを付加(プリペンド)した経路は劣後するため、2Gbps側にプリペンドすれば通常時は5Gbpsが優先される。\nB: 逆になる。\nC: 両方を使う。\nD: 高い値は優先になる。","第2章 BGP AS_PATH",
`rectangle "On-prem router" as r
DirectConnect(d1,"DX 5Gbps","preferred")
DirectConnect(d2,"DX 2Gbps","AS_PATH prepend")
rectangle "AWS" as a
r --> d1
r --> d2
d1 --> a
d2 ..> a`),
Q(105,6,"VPCトラフィックミラーリングのターゲットにNLBを使うが、ミラーされたパケットが届かない。正しい構成はどれか。",
["NLBのTCPリスナー(80)を使う","TLSリスナーを使う","ミラーターゲットにNLBを選び、VXLAN(UDP 4789)用のUDPリスナーを作成する","ALBをターゲットにする"],[3],
"ミラーはVXLAN(UDP 4789)でカプセル化されて送られるため、NLBにUDPリスナー(4789)が必要。ターゲットは「NLB」を選択する。\nA,B: TCP/TLSでは受信できない。\nD: ALBはミラーターゲットにできない。","第6章 トラフィックミラーリング",
`EC2(src,"Source EC2","")
rectangle "Mirror session" as ms
ElasticLoadBalancing(nlb,"NLB","UDP 4789")
EC2(an,"Analyzer","")
src --> ms
ms --> nlb : VXLAN
nlb --> an`),
Q(106,3,"オフィスからVPN経由で、VPC内の社内サイト(ALB配下)をプライベートドメイン名で引けるようにしたい。2つ選択してください。",
["プライベートホストゾーンにALBへのエイリアスレコードを作成する","パブリックホストゾーンにプライベートIPを登録する","Route 53 Resolverのインバウンドエンドポイントを作成し、オフィスのDNSから条件付き転送する","オフィスのPCでhostsファイルを管理する","Resolverのアウトバウンドエンドポイントを作成する"],[1,3],
"PHZでALBへのエイリアスを作り、オフィスDNSからインバウンドエンドポイントへ条件付き転送する。\nB: 公開される。\nD: 管理が非効率。\nE: AWS→オンプレ方向。","第3章 ハイブリッドDNS",
`rectangle "Office DNS" as dns
VPCVPNConnection(vpn,"VPN","")
rectangle "Resolver inbound" as ie
Route53(phz,"PHZ alias -> ALB","")
ElasticLoadBalancing(alb,"ALB","")
dns --> vpn
vpn --> ie
ie --> phz
phz --> alb`),
Q(107,6,"NATゲートウェイのデータ処理量が急増した。原因(宛先)を調査したい。2つ選択してください。",
["NATゲートウェイのENIでVPCフローログを有効にし、CloudWatch Logs Insightsで集計する","CloudTrailのログを分析する","NATゲートウェイのENIのフローログをS3に出力し、Athenaで集計する","S3のサーバーアクセスログを有効にする","AWS Configのタイムラインを確認する"],[1,3],
"NAT GWのENIのフローログで宛先を分析でき、出力先がCloudWatch LogsならLogs Insights、S3ならAthenaで集計できる。\nB,E: 通信量は記録されない。\nD: 宛先の特定にならない。","第6章 フローログ分析",
`VPCNATGateway(nat,"NAT GW","ENI flow logs")
CloudWatch(cw,"CloudWatch Logs Insights","")
SimpleStorageService(s3,"S3","")
Athena(ath,"Athena","")
nat --> cw
nat --> s3
ath --> s3`),
Q(108,7,"ALB背後のWebサービスを、承認した顧客アカウントだけにPrivateLinkで公開したい。2つ選択してください。",
["ALBをターゲットとするNLBを作成し、エンドポイントサービスに関連付ける","ALBを直接エンドポイントサービスに関連付ける","エンドポイントサービスを公開しVPCピアリングで接続する","顧客のプリンシパルを許可リストに登録し、接続の承諾を必須にする","顧客にALBのDNS名を通知する"],[1,4],
"エンドポイントサービスはNLB/GWLBのみ関連付け可能なので、ALBをターゲットとするNLBを使い、許可プリンシパル+承諾必須で制限する。\nB: ALBは直接関連付けられない。\nC: ピアリングは不要でCIDR制約もある。\nE: 公開されることになる。","第7章 PrivateLink",
`rectangle "Customer VPC" as cu
VPCEndpoints(ep,"Interface endpoint","")
ElasticLoadBalancing(nlb,"NLB","Endpoint service")
ElasticLoadBalancing(alb,"ALB","")
cu --> ep
ep --> nlb : allowed principals
nlb --> alb`),
Q(109,5,"医療系ワークロードで、転送中の暗号化、クラウド内のトラフィック検査、費用保護を含むDDoS対策が必要。3つ選択してください。",
["AWS Shield Standardのみ","Direct Connect(物理接続はそのまま暗号化なし)","Webアプリだけにセキュリティグループを使う","MACsec対応のDirect Connect専用接続","Gateway Load Balancer+サードパーティFWで検査する","AWS Shield Advancedを有効化する"],[4,5,6],
"MACsecでDX区間を暗号化、GWLB+FWでクラウド内を検査、Shield AdvancedでDDoS対策と費用保護を得る。\nA: 費用保護や高度対策なし。\nB: 暗号化なし。\nC: 検査機能にならない。","第5章 暗号化/DDoS対策",
`rectangle "On-prem" as onp
DirectConnect(dx,"DX MACsec","")
ElasticLoadBalancing(gw,"GWLB","")
EC2(fw,"3rd party FW","")
Shield(sh,"Shield Advanced","")
onp --> dx
dx --> gw
gw --> fw
sh ..> gw`),
Q(110,7,"SaaS事業者がAWSに移行する。AWS上の顧客はVPCから直接、オンプレの顧客は(アドレスが重複する場合もあるため)IPsecで接続させたい。どの組合せか。",
["全顧客にVPNを使う","AWS顧客にはPrivateLink、オンプレ顧客のVPNはVPC内のサードパーティルーター(NAT機能付き)で終端する","全顧客にVPCピアリングを使う","全顧客にDirect Connectを使う"],[2],
"AWS顧客にはPrivateLinkでIP重複を回避しつつ公開、オンプレ顧客のIPsecはNAT可能なVPC内ルーターで終端して重複を吸収する。\nA: AWS顧客には非効率。\nC: オンプレに使えず、CIDR重複不可。\nD: 契約・時間が過大で個別対応に向かない。","第7章 PrivateLink / VPN",
`rectangle "AWS customer VPC" as av
VPCEndpoints(ep,"Interface endpoint","")
ElasticLoadBalancing(nlb,"NLB","")
rectangle "On-prem customer" as oc
EC2(rt,"3rd party router (NAT)","IPsec")
av --> ep
ep --> nlb
oc --> rt : IPsec`),
Q(111,3,"3か月間の移行期間のみ、VPC内EC2からオンプレのドメイン名を解決したい。VPNは用意できる。最小の構成は?",
["Resolverアウトバウンドエンドポイントと転送ルールを作成する(VPNで到達可能)","インバウンドエンドポイントを作成する","Route 53プライベートホストゾーンにオンプレのレコードを手動で複製する","EC2上にDNSサーバーを構築する"],[1],
"AWS→オンプレの名前解決はアウトバウンドエンドポイントと転送ルール(VPCに関連付け)で実現する。\nB: 方向が逆。\nC,D: 運用負荷が大きい。","第3章 Resolver",
`EC2(ec2,"EC2","")
rectangle "Resolver outbound + rule" as oe
VPCVPNConnection(vpn,"VPN","")
rectangle "On-prem DNS" as dns
ec2 --> oe
oe --> vpn
vpn --> dns`),
];
