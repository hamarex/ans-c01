const {d}=require('./lib');
const Q=(no,ch,body,choices,answer,explain,pages,dg)=>({no,ch,body,choices,answer,explain,pages,dg:d(dg)});
module.exports=[
Q(74,2,"オンプレミスのデータセンターから、us-east-1とeu-west-1の両方のVPCにアクセスしたい。各リージョンにはTransit Gatewayがあり、リージョン間ピアリングで接続済みである。Direct Connectは1本のみ契約している。どう構成すべきか。",
["各VPCにプライベートVIFを作成する","パブリックVIFを作成し、各TGWのパブリックIPへ接続する","Direct Connectゲートウェイにトランジット仮想インターフェイスを作成し、両リージョンのTGWを関連付ける","プライベートVIFをDirect Connectゲートウェイに作成し、各TGWを関連付ける"],[3],
"トランジットVIFはDXゲートウェイに作成し、複数リージョンのTGWを関連付けられる。1本のDXで全リージョンに到達できる。\nA: VPCごとのVIFは拡張性が低く、VIF上限も消費する。\nB: パブリックVIFはTGWへの接続に使えない。\nD: TGWの関連付けにはトランジットVIFが必要(プライベートVIFはVGW用)。","第2章 Direct Connectゲートウェイ / トランジットVIF",
`rectangle "On-prem DC" as onp
DirectConnect(dx,"Direct Connect","Transit VIF")
rectangle "DX Gateway" as dxgw
TransitGateway(t1,"TGW us-east-1","")
TransitGateway(t2,"TGW eu-west-1","")
onp --> dx
dx --> dxgw
dxgw --> t1
dxgw --> t2
t1 <--> t2 : peering`),
Q(75,6,"ALBの背後で動作するアプリについて、レスポンスコード、リクエストパス、レイテンシ、クライアントIPを取得して分析したい。最も適切な方法はどれか。",
["VPCフローログを有効化し、CloudWatch Logs Insightsで分析する","CloudTrailのデータイベントを有効化する","ALBのメトリクスをCloudWatchでエクスポートする","ALBのアクセスログを有効化してS3に出力し、Athenaでクエリする"],[4],
"ALBアクセスログ(S3出力)にはクライアントIP、リクエストURL、ELB/ターゲットのステータスコード、処理時間が含まれ、Athenaで分析できる。\nA: フローログはL3/L4情報のみでパスやステータスコードは無い。\nB: CloudTrailはAPI操作の記録でありHTTPリクエストは対象外。\nC: メトリクスは集計値でリクエスト単位の情報は無い。","第6章 ALBアクセスログ",
`ElasticLoadBalancing(alb,"ALB","")
EC2(ec2,"App","")
SimpleStorageService(s3,"S3","Access logs")
Athena(ath,"Athena","")
alb --> ec2
alb --> s3 : logs
ath --> s3 : query`),
Q(76,6,"Lambda関数をターゲットとするALBで、クライアントにエラーが返っている。受信したリクエストのエラー内容を調べたい。どうすべきか。",
["ALBのアクセスログをCloudWatch Logsに出力する","ALBのアクセスログを有効にしてS3に出力し、Athenaで検索する","VPCフローログを有効化してAthenaで検索する","ALBにX-Rayを有効化する"],[2],
"ALBアクセスログの出力先はS3のみで、error_reasonやステータスコードをAthenaで検索して確認する。\nA: ALBアクセスログはCloudWatch Logsに直接出力できない。\nC: フローログにLambdaターゲットのL7エラー情報は無い。\nD: ALB自体はX-Rayトレースを出力しない。","第6章 ALBアクセスログ",
`ElasticLoadBalancing(alb,"ALB","")
Lambda(fn,"Lambda target","")
SimpleStorageService(s3,"S3","Access logs")
Athena(ath,"Athena","")
alb --> fn
alb --> s3
ath --> s3`),
Q(77,4,"世界中の企業顧客がALB上のアプリへHTTPSで低遅延にアクセスする。顧客側のファイアウォールでは接続先を少数の固定IPに限定したい。どれが最も適切か。",
["ALBにElastic IPを関連付ける","AWS Global Acceleratorを作成し、ALBをエンドポイントに登録して2つの静的IPを顧客に通知する","Route 53のレイテンシールーティングでALBを複数リージョンに配置する","CloudFrontをALBの前段に置き、ディストリビューションのIPを通知する"],[2],
"Global AcceleratorはAWSグローバルネットワーク経由で低遅延を実現し、2つの固定anycast IPを提供する。ALBもエンドポイントにできる。\nA: ALBにEIPは関連付けられない。\nC: IPは固定されず、DNSで変動する。\nD: CloudFrontのIPは多数かつ変動し、限定許可に向かない。","第4章 Global Accelerator",
`rectangle "企業顧客(FW)" as cu
GlobalAccelerator(ga,"Global Accelerator","固定IP x2")
ElasticLoadBalancing(alb,"ALB","")
cu --> ga : HTTPS
ga --> alb`),
Q(78,2,"オンプレミスの2つのDCがDirect Connect(トランジットVIF)でAWSに接続されている(アクティブ/パッシブ)。AWSからオンプレへの通信はプライマリDCを優先したい。正しい設定はどれか。",
["プライマリDCのルートにローカルプリファレンスコミュニティ7100、セカンダリに7300を付ける","プライマリDCのルートにローカルプリファレンスコミュニティ7300、セカンダリに7100を付ける","プライマリDCのルートにAS_PATHを付加する","両DCのルートに同じコミュニティ7200を付ける"],[2],
"AWS側のローカルプリファレンスは7300(高)>7200(中)>7100(低)の順で、値が高い経路が優先される。\nA: 逆で、セカンダリが優先される。\nC: プライマリにAS_PATHを付加すると劣後する。\nD: 同値では優先度差が付かない(ECMP等になる)。","第2章 BGPコミュニティ",
`rectangle "Primary DC" as p
rectangle "Secondary DC" as s
DirectConnect(d1,"DX 1","community 7300")
DirectConnect(d2,"DX 2","community 7100")
TransitGateway(tgw,"TGW","")
p --> d1
s --> d2
d1 --> tgw : preferred
d2 ..> tgw : standby`),
Q(79,2,"TGWにSite-to-Site VPNを接続しECMPを有効にしたところ、往路と復路が別トンネルになり、オンプレのステートフルなCGWで通信がドロップされる。VPN帯域を維持したまま解消するには、どうするか。",
["静的ルーティングのVPNをアクティブ/アクティブで構成する","ECMPを無効化してトンネル1本のみ使用する","CGWで受信したトンネルと同じトンネルから応答を返す対称ルーティングにする","トンネルをアクセラレーテッドVPNに変更する"],[3],
"非対称が原因なので、CGW側で受信トンネルへ応答を返す(対称化)ことで、ECMPによる帯域を保ったままドロップを解消できる。\nA: TGWのECMPはBGP(動的)VPNのみ対応で静的は不可。\nB: 帯域が減る。\nD: アクセラレーテッドVPNは経路を変えるだけで非対称は解消しない。","第2章 Site-to-Site VPN / ECMP",
`TransitGateway(tgw,"TGW","ECMP")
VPCVPNConnection(vpn,"VPN 2 tunnels","BGP")
VPCCustomerGateway(cgw,"CGW","symmetric return")
tgw --> vpn
vpn --> cgw : tunnel1
vpn --> cgw : tunnel2`),
Q(80,6,"EC2インスタンスから発信されるTCP通信について、送信元/宛先IP・ポートに加えペイロード先頭8バイトまで収集し分析したい。どれが適切か。",
["EC2のENIをソースとするVPCトラフィックミラーリングでパケットを収集し、CloudWatch Logsに送って分析する","NATゲートウェイをソースとするトラフィックミラーリングを構成する","VPCフローログのカスタムフォーマットにペイロードを追加する","インターネットゲートウェイにフローログを設定する"],[1],
"トラフィックミラーリングはNitro EC2のENIをソースにしてパケット(ペイロード含む)を取得でき、パケット長を指定して先頭部分のみ収集し、ターゲット上のエージェントでCloudWatch Logsへ送れる。\nB: NATゲートウェイはミラーのソースにできない。\nC: フローログにペイロード項目は無い。\nD: IGWはフローログのリソースではなく、ペイロードも取れない。","第6章 トラフィックミラーリング",
`EC2(src,"Source EC2","ENI")
EC2(tgt,"Mirror target","agent")
CloudWatch(cw,"CloudWatch Logs","")
src --> tgt : VXLAN mirror
tgt --> cw`),
Q(81,8,"オンプレミスとVPCをDirect ConnectとバックアップのSite-to-Site VPNで接続している。構成をIPv6デュアルスタックに最短で移行したい。2つ選択してください。",
["既存VPNのトンネルIPバージョンをIPv6に変更する","デュアルスタックの新しいVPN接続を作成し、切替後に旧VPNを削除する","既存のVIFにIPv6のBGPピアを追加する","Direct Connect接続を削除してVPNのみにする","パブリックVIFを新規作成してプライベートVIFの代わりにする"],[2,3],
"VPNのトンネル内IPバージョンは作成後に変更できないため、デュアルスタックの新VPNを作って旧VPNを削除する。VIFは同一VIFにIPv6のBGPピアを追加できる。\nA: 変更不可。\nD: 冗長性を失う。\nE: パブリックVIFでVPC内リソースへは到達できない。","第8章 IPv6移行",
`rectangle "On-prem" as onp
DirectConnect(dx,"DX VIF","IPv4+IPv6 BGP peer")
VPCVPNConnection(vpn,"New dual-stack VPN","")
TransitGateway(tgw,"TGW","")
onp --> dx
onp --> vpn
dx --> tgw
vpn --> tgw`),
Q(82,6,"Direct Connectの物理接続は稼働しており、オンプレルーターでAWS側のMACアドレスもARPで確認できるが、プライベートVIFがDOWNのままである。原因として最も可能性が高いものはどれか。",
["VLAN IDの不一致","顧客ルーターでBGPのTCPポート179が遮断されている","物理ポートの光レベル低下","MTUが9001に設定されている"],[2],
"ARPが見えていればL1/L2とVLANは正常で、残るのはBGPセッション確立の問題。BGPはTCP179を使うため、ルーターのACL/FWによる遮断が典型原因。\nA: VLAN不一致ならARPが解決しない。\nC: 光レベル低下ならリンク自体が不安定/DOWN。\nD: MTUはBGPのUP/DOWNの直接原因ではない。","第6章 Direct Connectトラブルシューティング",
`rectangle "Customer router\\nTCP179 allow" as r
DirectConnect(dx,"DX","Private VIF")
rectangle "VGW / DXGW" as g
r --> dx : ARP OK
dx --> g : BGP TCP179`),
Q(83,8,"VGWではなくTGWを使うハイブリッド構成(Direct Connect トランジットVIFとVPN)をIPv6対応にしたい。インターネットからの着信は遮断し、VPC内からの発信のみ許可する。変更を最小にするのはどれか。",
["トランジットVIFにIPv6のBGPピアを追加し、VPNをIPv6対応にし、egress-only インターネットゲートウェイを追加する","VPCにNATゲートウェイを追加してIPv6を変換する","プライベートVIFを新規に作成する","インターネットゲートウェイを追加し、セキュリティグループで着信を拒否する"],[1],
"トランジットVIFは既存VIFにIPv6 BGPピアを追加でき、VPNはIPv6対応で構成し、IPv6の発信専用はegress-only IGWを使う。\nB: IPv6のNATGWは(NAT64)用途が異なる。\nC: 不要な作り直し。\nD: IGWは双方向になり、SGだけでは要件の遮断として設計が不適切。","第8章 IPv6",
`rectangle "On-prem" as onp
DirectConnect(dx,"Transit VIF","IPv6 BGP")
VPCVPNConnection(vpn,"VPN IPv6","")
TransitGateway(tgw,"TGW","")
rectangle "VPC\\negress-only IGW" as vpc
onp --> dx
onp --> vpn
dx --> tgw
vpn --> tgw
tgw --> vpc`),
Q(84,4,"スポークVPCのインスタンスがGateway Load Balancerによる検査を経てインターネットへ出る(分散型検査)。正しいトラフィックの流れはどれか。",
["インスタンス → GWLBエンドポイント → GWLB → アプライアンス → GWLB → GWLBエンドポイント → IGW","インスタンス → IGW → GWLB → アプライアンス → インターネット","インスタンス → GWLB → GWLBエンドポイント → アプライアンス → IGW","インスタンス → アプライアンス → GWLBエンドポイント → GWLB → IGW"],[1],
"ワークロードのルートで0.0.0.0/0をGWLBエンドポイントに向け、エンドポイント→GWLB→アプライアンス(GENEVE)で検査後、同経路で戻りエンドポイントのサブネットのルートでIGWへ出る。\nB,C,D: エンドポイントはGWLBの前段にあり、アプライアンスへはGWLB経由でのみ到達する。IGWは検査後でなければならない。","第4章 Gateway Load Balancer",
`EC2(ec2,"Workload","")
rectangle "GWLB Endpoint" as ep
ElasticLoadBalancing(gw,"GWLB","")
EC2(app,"Appliance","")
VPCInternetGateway(igw,"IGW","")
ec2 --> ep : 1
ep --> gw : 2
gw --> app : 3 GENEVE
app --> gw : 4
gw --> ep : 5
ep --> igw : 6`),
Q(85,8,"既存VPC(VGW経由のVPN)がある。別リージョンに新VPCを作り、IPv6を含むオンプレとの通信もサポートしたい。どうするか。",
["VGWを新VPCにもアタッチする","各リージョンにTGWを作成してピアリングし、IPv4/IPv6対応のVPNをTGWに作成する","VPCピアリングで新VPCを接続しVGW経由でIPv6を通す","既存VGWのVPNをIPv6対応に変更する"],[2],
"VGWのVPNはIPv6トラフィックをサポートしない。TGWはIPv6対応のVPNを終端でき、リージョン間ピアリングで拡張できる。\nA: VGWは単一VPCにのみアタッチ。\nC: VPCピアリングはエッジ間(VPN)転送不可。\nD: VGWでは不可。","第8章 TGW / IPv6",
`rectangle "On-prem" as onp
VPCVPNConnection(vpn,"VPN IPv4/IPv6","")
TransitGateway(t1,"TGW region A","")
TransitGateway(t2,"TGW region B","")
onp --> vpn
vpn --> t1
t1 <--> t2 : peering`),
Q(86,1,"NATゲートウェイ経由のトラフィックが予想外に増え課金が増加している。原因を調査して費用を削減したい。2つ選択してください。",
["NATゲートウェイのAZを減らす","NATゲートウェイのENIでVPCフローログを有効化し、宛先を特定する","S3/DynamoDB宛てにはゲートウェイエンドポイントを作成し、ルートテーブルに関連付ける","S3/DynamoDB用にインターフェイスエンドポイントのみ使う","NATゲートウェイをNATインスタンスに置換する"],[2,3],
"フローログで通信先を特定し、S3/DynamoDB宛てはゲートウェイエンドポイント(無料)をルートテーブルに関連付けてNAT経由を回避する。\nA: 可用性が下がるだけで根本対策でない。\nD: DynamoDBにインターフェイスは時間課金とデータ処理課金が発生しゲートウェイが安価。\nE: 運用負荷が増え、課金原因の調査もしていない。","第1章 NATゲートウェイ / VPCエンドポイント",
`EC2(ec2,"Private EC2","")
VPCNATGateway(nat,"NAT GW","flow logs")
VPCEndpoints(gwe,"Gateway endpoint","S3/DynamoDB")
SimpleStorageService(s3,"S3","")
ec2 --> gwe
gwe --> s3
ec2 ..> nat : other`),
Q(87,7,"Organizationsの各アカウントのユーザーに、IPAMで割り当てられたプール由来のCIDR以外ではVPCを作成させたくない。どう強制するか。",
["各アカウントのIAMポリシーでVPC作成を許可制にする","SCPで、ec2:Ipv4IpamPoolIdが指定プールでない場合にCreateVpc/AssociateVpcCidrBlockを拒否する","RAMでVPCを共有する","IPAMのCIDRにタグを付ける"],[2],
"SCPは組織全体で例外なく適用でき、ec2:Ipv4IpamPoolId条件キーでプール由来でないCIDRのVPC作成/CIDR関連付けを拒否できる。\nA: アカウント管理者に回避され強制力が弱い。\nC: RAMはプール共有で、強制ではない。\nD: タグは強制手段ではない。","第7章 VPC IPAM",
`rectangle "Organizations\\nSCP: deny non-IPAM CIDR" as org
rectangle "IPAM pool\\n(shared via RAM)" as ipam
rectangle "Member account VPC" as vpc
org --> vpc : CreateVpc check
ipam --> vpc : allocate CIDR`),
Q(88,2,"事業部(BU)ごとにVPCを分離しつつ、複数リージョンに拡張したい。運用負荷を抑えるにはどれが最適か。",
["BUごとにTGWを作成しピアリングする","BUごとにVPCピアリングメッシュを構成する","BUごとにTGWルートテーブルとNACLで管理する","AWS Cloud WANでBUごとにセグメントを作成し、VPCアタッチメントを関連付ける"],[4],
"Cloud WANのセグメントは既定で相互隔離され、単一のコアネットワークポリシーで複数リージョンに展開できる。\nA,C: リージョンごとの個別管理で運用負荷が大きい。\nB: メッシュは拡張性が低い。","第2章 AWS Cloud WAN",
`CloudWAN(cw,"Cloud WAN core network","")
rectangle "Segment BU-A" as a
rectangle "Segment BU-B" as b
rectangle "VPC (attachment)" as va
rectangle "VPC (attachment)" as vb
cw --> a
cw --> b
a --> va
b --> vb`),
Q(89,2,"Direct Connect専用接続(10Gbps)の通信をMACsecで暗号化したい。2つ選択してください。",
["CKN/CAKペアを接続に関連付け、暗号化モードを設定する","接続にIPsec VPNを重ねる","パブリックVIFでTLSを必須にする","ホスト型接続に変更する","オンプレルーターにも同じMACsecキー(CKN/CAK)を設定する"],[1,5],
"MACsecは専用接続でCKN/CAKを関連付け、暗号化モード(should_encrypt等)を設定し、オンプレルーター側にも同一鍵を設定する。\nB: これはMACsecではなくIPsecで、要件と異なる。\nC: VIFの種別はL2暗号化と無関係。\nD: MACsecは専用接続のみ(ホスト型は不可)。","第2章 MACsec",
`rectangle "Customer router\\nCKN/CAK" as r
DirectConnect(dx,"Dedicated connection","CKN/CAK + should_encrypt")
rectangle "AWS DX location" as loc
r --> dx : MACsec
dx --> loc`),
Q(90,7,"アカウントAが共有したTGWにアカウントBのVPCが接続済み。VPCに新しいAZのサブネットを追加したがTGWからそのサブネットのリソースに通信できない。対処はどれか。",
["アカウントBでTGWアタッチメントに新しいサブネットを追加する","TGWのルートテーブルに新サブネットのCIDRを静的追加する","RAM共有を再作成する","TGWの自動承諾を有効にする"],[1],
"TGW VPCアタッチメントは、通信させたいAZごとにサブネットを明示的に指定する必要がある。新AZのサブネットをアタッチメントへ追加する。\nB: VPC CIDR単位で伝播されるのでルート追加は無関係。\nC,D: 共有・承諾は既に完了している。","第7章 TGW VPCアタッチメント",
`TransitGateway(tgw,"Shared TGW","Account A")
rectangle "Account B VPC\\nsubnet AZ-a / AZ-c(new)" as vpc
tgw --> vpc : attachment includes new subnet`),
Q(91,4,"AWS上とオンプレのWebサーバー群へTLSパススルーでHTTPS通信を分散し、クライアントがCookie非対応のためセッション固定も必要である。オンプレとはDirect Connectで接続済み。どれを使うか。",
["ALBにオンプレのIPアドレスターゲットを登録する","Classic Load Balancer","NLBにAWSのインスタンスとオンプレIPを登録し、スティッキーセッション(送信元IP)を有効にする","Route 53加重ルーティング"],[3],
"NLBはIPターゲットでオンプレのプライベートIPを登録でき、TLSパススルーが可能で、送信元IPベースのスティッキーセッションを使える。\nA: ALBのスティッキーはCookieに依存し、パススルーも不可。\nB: オンプレIPを登録できない。\nD: セッション固定にならずL4の健康管理も異なる。","第4章 NLB",
`ElasticLoadBalancing(nlb,"NLB","sticky: source IP")
EC2(ec2,"EC2","")
rectangle "On-prem server\\n(via DX)" as onp
nlb --> ec2
nlb --> onp`),
];
