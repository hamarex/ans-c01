const {d}=require('./lib');
const Q=(no,ch,body,choices,answer,explain,pages,dg)=>({no,ch,body,choices,answer,explain,pages,dg:d(dg)});
module.exports=[
Q(112,2,"eu-west-2のTGWがDirect Connectでオンプレと接続されている。eu-central-1に新VPCを作り、オンプレとeu-west-2のVPCへ接続したい。既存のDirect Connectへの影響は最小にしたい。",
["eu-central-1に新規Direct Connectを契約する","eu-central-1にTGWを作成し、eu-west-2のTGWとピアリングして静的ルートで相互に到達させる","新VPCとeu-west-2の各VPCをVPCピアリングする","eu-central-1にVPNを作ってオンプレに接続する"],[2],
"新リージョンにTGWを作成しピアリングすれば、既存DXを変更せずに静的ルートでオンプレ/eu-west-2へ到達できる(DXゲートウェイの許可プレフィックスに新CIDRを追加)。\nA,D: 追加コスト/設計変更が大きい。\nC: 各VPCへ個別でオンプレへは到達しない。","第2章 TGWピアリング",
`rectangle "On-prem" as onp
DirectConnect(dx,"DX","")
TransitGateway(t1,"TGW eu-west-2","")
TransitGateway(t2,"TGW eu-central-1","")
onp --> dx
dx --> t1
t1 <--> t2 : peering + static routes`),
Q(113,2,"ロンドンのオフィスと米国DC、さらにus-east-1とeu-west-2のVPC間を相互接続したい。どうするか。",
["新しいDXを既存のDirect Connectゲートウェイに接続し、eu-west-2のTGWも関連付け、両リージョンのTGWをピアリングする","VPCピアリングのみを使う","DXゲートウェイを別々に作る","インターネットVPNのみで接続する"],[1],
"DXゲートウェイに両拠点のDXとTGWを関連付け、TGW間ピアリングでVPC間をつなぐ。\nB: オンプレとは接続できない。\nC: 拠点間のつながりが分断される。\nD: 品質・帯域で不十分。","第2章 DXゲートウェイ / TGW",
`rectangle "London office" as lo
rectangle "US DC" as us
DirectConnect(d1,"DX London","")
DirectConnect(d2,"DX US","")
rectangle "DX Gateway" as dxgw
TransitGateway(t1,"TGW us-east-1","")
TransitGateway(t2,"TGW eu-west-2","")
lo --> d1
us --> d2
d1 --> dxgw
d2 --> dxgw
dxgw --> t1
dxgw --> t2
t1 <--> t2`),
Q(114,6,"リージョン間TGW構成で、あるEC2同士が通信できない。調査方法として適切なのはどれか。",
["CloudTrailを確認する","Cost Explorerを確認する","Network Managerのルートアナライザーで経路を確認し、VPCルートテーブルとフローログでSG/NACLの許可・拒否を確認する","EC2を再起動する"],[3],
"経路(TGWルートテーブル)はルートアナライザー、SG/NACLによる拒否はフローログのREJECTで確認する。\nA,B: 疎通原因は特定できない。\nD: 根本原因の調査でない。","第6章 Network Manager",
`EC2(a,"EC2 A","Region 1")
TransitGateway(t1,"TGW 1","")
TransitGateway(t2,"TGW 2","Route Analyzer")
EC2(b,"EC2 B","Region 2")
a --> t1
t1 <--> t2
t2 --> b`),
Q(115,2,"2つのリージョンにDirect Connectを張り、拠点間のフェイルオーバーとリージョン間の距離に応じた経路を維持したい。どうするか。",
["各リージョンのVPCにプライベートVIFを作る","パブリックVIFを使う","各リージョンのDXでトランジットVIFを作ってDXゲートウェイに接続し、各リージョンのTGWを関連付けてTGW間をピアリングする","VPCピアリングのみを使う"],[3],
"DXゲートウェイ+トランジットVIFで各TGWへ接続し、TGWピアリングでリージョン間をつなぐ構成が拡張性・冗長性に優れる。\nA: VIF数が増え管理が複雑。\nB: VPC内へは到達しない。\nD: DXに到達できない。","第2章 DXゲートウェイ",
`DirectConnect(d1,"DX Region 1","Transit VIF")
DirectConnect(d2,"DX Region 2","Transit VIF")
rectangle "DX Gateway" as g
TransitGateway(t1,"TGW R1","")
TransitGateway(t2,"TGW R2","")
d1 --> g
d2 --> g
g --> t1
g --> t2
t1 <--> t2 : peering`),
Q(116,6,"SG、NACL、ルートの変更後にVPC内リソース間の疎通を自動確認したい。どうするか。",
["CloudTrailのログを毎日目視する","変更APIをEventBridgeで検知し、Lambdaから Reachability Analyzerの分析を実行する","VPCフローログを有効化する","EC2のpingを定期実行する"],[2],
"EventBridgeで変更を検知→LambdaでReachability Analyzerを起動すれば、設定ベースで到達性を自動検証できる。\nA: 手動。\nC: 実通信が無いと判定できない。\nD: 設定の影響を事前検証できない。","第6章 Reachability Analyzer",
`EventBridge(eb,"EventBridge","SG/NACL/route change")
Lambda(fn,"Lambda","")
rectangle "Reachability Analyzer" as ra
eb --> fn
fn --> ra`),
Q(117,4,"8リージョンにALBを配置し、単一ドメインで利用者の遅延を最小化し、DNSキャッシュに依存せず即時にフェイルオーバーしたい。3つ選択してください。",
["各リージョンでドメインのACM証明書を取得し、ALBのHTTPSリスナーに設定する","us-east-1のACM証明書1枚を全リージョンのALBに設定する","Global Acceleratorを作成し、8リージョンのALBをエンドポイントグループに登録する","Route 53のレイテンシールーティングのみを使用する","CloudFrontで全リージョンのALBをオリジングループにする","Route 53でドメインのエイリアスレコードをGlobal Acceleratorに向ける"],[1,3,6],
"ACM証明書はリージョン固有なので各リージョンで取得し、Global Acceleratorで最寄りのリージョンへ誘導(DNSキャッシュ非依存で即時フェイルオーバー)、Route 53のエイリアスで単一ドメインにする。\nB: 証明書は他リージョンで使えない。\nD: DNSのTTLに依存する。\nE: オリジングループは2つのみ。","第4章 Global Accelerator / ACM",
`Route53(r53,"Route 53 alias","app.example.com")
GlobalAccelerator(ga,"Global Accelerator","")
ElasticLoadBalancing(a1,"ALB Region 1","ACM")
ElasticLoadBalancing(a2,"ALB Region 8","ACM")
r53 --> ga
ga --> a1
ga --> a2`),
Q(118,5,"50を超えるアカウントでAWS Firewall Managerを使うために必要な前提手順を3つ選択してください。",
["各アカウントでIAMユーザーを作成する","AWS Organizationsで組織を構成し、全機能を有効にする","Organizationsの管理アカウントから、Firewall Managerの管理者アカウントを指定する","VPCピアリングを全アカウント間に構成する","対象の全アカウント・全リージョンでAWS Configを有効にする","各アカウントにWAFを手動作成する"],[2,3,5],
"Firewall Managerは、Organizations(全機能)、Firewall Manager管理者アカウントの指定、対象アカウント/リージョンのAWS Config有効化が前提。\nA,D,F: 不要。","第5章 Firewall Manager",
`rectangle "Organizations\\n(all features)" as org
FirewallManager(fm,"Firewall Manager\\nadmin account","")
Config(cfg,"AWS Config\\nall accounts/regions","")
org --> fm : delegate
fm --> cfg : requires`),
Q(119,2,"Direct Connectのアクティブ/パッシブ冗長構成で、障害時のBGPフェイルオーバーに1分以上かかる。短縮するには?",
["BGPタイマーを増やす","Direct Connectの帯域を増やす","VIFを追加する","オンプレルーターでBFDを有効にする"],[4],
"BFDを有効にすると数秒程度でリンク障害を検知しフェイルオーバーできる(AWS側はBFD応答に対応)。\nA: 遅くなる。\nB,C: 検知時間には影響しない。","第2章 BFD",
`rectangle "Customer router\\nBFD enabled" as r
DirectConnect(d1,"DX Primary","BFD")
DirectConnect(d2,"DX Standby","BFD")
r --> d1
r --> d2`),
Q(120,6,"Direct Connectの接続はUPだがVIFがDOWNで、AWS側Peer IPにpingできない。確認すべき項目を3つ選択してください。",
["サブインターフェイスのIPアドレスとサブネットマスクがAWS提示のとおりか","BGPのMD5キーを変更する","ARPテーブルにAWS側のMACアドレスが見えているか","ルーターのCPU使用率を確認する","VLANタグがVIFのVLAN IDと一致するか","DXの物理ポート速度を変更する"],[1,3,5],
"VIF DOWNで物理接続UPの場合、L2/L3の確認としてサブインターフェイスのIP/マスク、ARPでAWS側MAC取得、VLAN IDの一致を確認する。\nB: BGP確立後の話。\nD,F: 関係が薄く、リンクはUP。","第6章 DXトラブルシューティング",
`rectangle "Customer router\\nsub-if / VLAN / ARP" as r
DirectConnect(dx,"DX connection UP","VIF DOWN")
rectangle "AWS peer IP" as a
r --> dx
dx --> a : ping / ARP`),
Q(121,2,"開発・テスト・本番・管理の4つのVPC(同一リージョン)にオンプレから接続し、管理VPCから各VPCへの監視通信のデータ転送料金を抑えたい。どれが最適か。",
["全VPCをTGWに接続しトランジットVIFを使う","VPCごとにプライベートVIFを作り、監視はオンプレ経由で折り返す","パブリックVIFを使う","DXゲートウェイにプライベートVIFで接続して各VPCのVGWを関連付け、管理VPCと他VPC間はVPCピアリングで監視する"],[4],
"DXゲートウェイで1本のVIFから全VPCへ到達でき、VPCピアリングはTGWのデータ処理料金がかからず、同一AZなら転送無料。\nA: TGWはデータ処理料金が発生する。\nB: DXのデータ転送料と帯域の無駄が生じる。\nC: VPC内に到達しない。","第2章 DXゲートウェイ / コスト",
`rectangle "On-prem" as onp
DirectConnect(dx,"DX","Private VIF")
rectangle "DX Gateway" as g
rectangle "Dev/Test/Prod VPC" as v
rectangle "Mgmt VPC" as m
onp --> dx
dx --> g
g --> v
g --> m
m <--> v : VPC peering (monitoring)`),
Q(122,2,"AWS Cloud WANで別セグメントにある2つのVPCを通信させたい。運用負荷を最小にするには?",
["VPCピアリングを追加する","TGWを追加する","セグメント間はデフォルトで通信可能なので何もしない","コアネットワークポリシーにセグメント共有(share)アクションを定義し、セグメント間でルートを共有する"],[4],
"セグメントは既定で隔離され、ポリシーでshareアクションを定義するとセグメント間でルートが共有される。\nA,B: Cloud WANの管理を複雑化する。\nC: 既定では通信不可。","第2章 Cloud WAN",
`CloudWAN(cw,"Cloud WAN policy","share segments")
rectangle "Segment A" as a
rectangle "Segment B" as b
rectangle "VPC A" as va
rectangle "VPC B" as vb
cw --> a
cw --> b
a --> va
b --> vb
a <--> b : share`),
Q(123,6,"アプリのサブネットのルートテーブルにインターネットゲートウェイ向けのデフォルトルートが追加されたら通知したい。最小の運用で実現する方法は?",
["VPCフローログを監視する","毎日ルートテーブルを手動確認する","CloudTrailのCreateRoute/ReplaceRouteイベント(0.0.0.0/0かつigw-宛て)をEventBridgeで検知し、SNSに通知する","GuardDutyを有効にする"],[3],
"ルート変更はCloudTrail管理イベントとして記録されるため、EventBridgeのイベントパターンで検知してSNS通知できる。\nA: 通信が無いと検知できない。\nB: 手動。\nD: ルート変更の検知ではない。","第6章 EventBridge / CloudTrail",
`rectangle "Route table change\\n0.0.0.0/0 -> igw" as rt
EventBridge(eb,"EventBridge","CloudTrail event")
SimpleNotificationService(sns,"SNS","email")
rt --> eb
eb --> sns`),
Q(124,2,"本番/非本番VPCは共有サービスVPCとだけ通信させ、本番と非本番の間は遮断したい。TGWルートテーブルはどう構成するか。",
["本番/非本番用のTGWルートテーブルには共有サービスのルートのみ伝播し、共有サービス用には本番・非本番の両方を伝播する","全アタッチメントを1つのルートテーブルに関連付ける","本番と非本番のルートを相互に伝播する","NACLだけで制御する"],[1],
"アタッチメントの関連付けルートテーブルでルートを分け、伝播を制御して到達範囲を限定する。\nB: 全部通信可能になる。\nC: 本番と非本番が通信できる。\nD: ルーティングでの隔離の方が確実。","第2章 TGWルートテーブル",
`TransitGateway(tgw,"TGW","")
rectangle "Prod RT: shared only" as r1
rectangle "NonProd RT: shared only" as r2
rectangle "Shared RT: prod + nonprod" as r3
tgw --> r1
tgw --> r2
tgw --> r3`),
Q(125,4,"ECC証明書によるTLSをロードバランサーで終端し、アプリが発行するCookieでステートフルな接続を維持したい。どう設定するか。",
["NLBのUDPリスナーを使う","Classic Load Balancerを使う","ALBのHTTPリスナーを使う","ALBにECC証明書のHTTPSリスナーを設定し、アプリケーションベースのスティッキーセッションを有効にする"],[4],
"ALBはECDSA証明書を使ったHTTPSリスナーに対応し、アプリのCookieを用いたアプリケーションベースのスティッキーに対応する。\nA: UDPでは不適。\nB: ECCやアプリCookie対応が限定的。\nC: TLS終端にならない。","第4章 ALB",
`rectangle "Client" as c
ElasticLoadBalancing(alb,"ALB","HTTPS ECC cert\\nsticky: app cookie")
EC2(ec2,"EC2","")
c --> alb
alb --> ec2`),
Q(126,6,"VPC内アプリのインターネット健全性イベント(CloudWatch Internet Monitor)を、外部の運用ツールに通知したい。最小の労力で実現する方法は?",
["VPCフローログを外部に転送する","CloudWatchメトリクスストリームのみを使う","Lambdaでポーリングする","Internet MonitorのヘルスイベントをEventBridgeで受け、API宛先として外部ツールを指定する"],[4],
"Internet MonitorはヘルスイベントをEventBridgeに発行するため、EventBridgeルール+API宛先で外部ツールに直接送信できる。\nA: 無関係。\nB: ヘルスイベントではない。\nC: 運用負荷が高い。","第6章 Internet Monitor",
`rectangle "Internet Monitor\\nhealth event" as im
EventBridge(eb,"EventBridge rule","")
rectangle "API destination\\nexternal tool" as ext
im --> eb
eb --> ext`),
Q(127,5,"全送信を遮断するホストファイアウォールのEC2で、インスタンスメタデータ(IMDS)を使う必要がある。例外ルールはどれか。",
["169.254.169.253 宛て UDP53 を許可","169.254.169.254 宛て TCP443 を許可","169.254.169.254 宛て TCP80 のアウトバウンドを許可","fd00:ec2::254 宛て TCP80 のみ許可"],[3],
"IMDSは169.254.169.254のTCP80で提供される(IPv6は有効化時のみfd00:ec2::254)。\nA: AmazonのDNS。\nB: HTTPSではない。\nD: IPv6エンドポイントは既定で無効。","第5章 IMDS",
`EC2(ec2,"EC2\\nhost firewall","allow 169.254.169.254:80")
rectangle "IMDS 169.254.169.254" as imds
ec2 --> imds : TCP 80`),
Q(128,4,"FWアプライアンスによる検査とNATを、最もコスト効率良く構成するには?",
["アプライアンスの前後にALBとNATゲートウェイを置く","GWLBをターゲットにアプライアンスを配置し、NICをプライベート/パブリックに分け、アプライアンスのNATでインターネットへ出す","アプライアンスをパブリックに置く","NLBを2段にする"],[2],
"GWLBで検査し、アプライアンス自身がNATを行えばNATゲートウェイのコストが不要になる。\nA: NAT GWの料金が追加。\nC: セキュリティ上の問題。\nD: 透過的検査にならない。","第4章 GWLB",
`rectangle "Spoke VPC" as sp
ElasticLoadBalancing(gw,"GWLB","")
EC2(fw,"FW appliance + NAT","private NIC / public NIC")
VPCInternetGateway(igw,"IGW","")
sp --> gw
gw --> fw
fw --> igw`),
Q(129,4,"ビューア〜CloudFront〜ALB〜EC2の全区間をHTTPSにしたい。3つ選択してください。",
["CloudFrontにACMのカスタム証明書(us-east-1)を設定し、ビューアプロトコルをHTTPSへリダイレクトにする","ALBにHTTPリスナーのみ残す","CloudFront→ALBのオリジンプロトコルポリシーをHTTP onlyにする","ALBにACM証明書のHTTPSリスナーを設け、HTTPリスナーを削除する","EC2にも証明書を導入し、HTTPSのターゲットグループを使う","EC2のポートを80に統一する"],[1,4,5],
"各区間の暗号化として、CloudFrontのビューア向け証明書とHTTPSリダイレクト、ALBのHTTPS化(オリジンはHTTPSのみ)、ALB→EC2のHTTPSターゲットグループが必要。\nB,C,F: 平文区間が残る。","第4章 エンドツーエンドHTTPS",
`rectangle "Viewer" as v
CloudFront(cf,"CloudFront","HTTPS")
ElasticLoadBalancing(alb,"ALB","HTTPS listener")
EC2(ec2,"EC2","HTTPS TG")
v --> cf
cf --> alb : HTTPS
alb --> ec2 : HTTPS`),
Q(130,2,"2つのオンプレDC間の専用回線が不安定。既存のDirect Connect接続(トランジットVIF)をバックアップ経路にしたい。どうするか。",
["DC間にVPNを追加する","DXゲートウェイの代わりにVGWを使う","TGWにDC間のルートを追加する","両DCのVIFでSiteLinkを有効にして、AWSバックボーン経由でDC間を直接接続する"],[4],
"Direct Connect SiteLinkは、同じDXゲートウェイに接続したDX拠点間をAWSバックボーンで直接つなぐ。\nA,B,C: SiteLinkのような専用経路にはならない。","第2章 SiteLink",
`rectangle "DC 1" as d1
rectangle "DC 2" as d2
DirectConnect(x1,"DX 1","SiteLink")
DirectConnect(x2,"DX 2","SiteLink")
rectangle "DX Gateway" as g
d1 --> x1
d2 --> x2
x1 --> g
x2 --> g
x1 <--> x2 : SiteLink`),
Q(131,8,"IPv6専用サブネットのEC2が、IPv4のみのサービスと通信できない。解決するには?",
["サブネットでDNS64を有効にし、64:ff9b::/96をNATゲートウェイ(NAT64)に向けるルートを追加する","IPv4アドレスを追加する","egress-only IGWを追加する","VPCエンドポイントを追加する"],[1],
"DNS64がIPv4宛てをIPv6にマップし、64:ff9b::/96をNATゲートウェイへ向ければNAT64で変換される。\nB: IPv6専用では付与できない。\nC: IPv4へは変換されない。\nD: 目的が異なる。","第8章 DNS64 / NAT64",
`EC2(ec2,"IPv6-only EC2","DNS64")
VPCNATGateway(nat,"NAT GW","NAT64")
rectangle "IPv4-only service" as s
ec2 --> nat : 64:ff9b::/96
nat --> s`),
Q(132,2,"単一のCGW・単一のISPで構成されたVPNが切断されたが通知がなかった。可用性と通知を改善するには?",
["TunnelStateメトリクスの監視のみ追加する","第2のCGW(別ISP)を使った2本目のVPNを作成し、各VPNにTunnelStateアラーム(1未満)を設定して通知する","VPN帯域を増やす","Direct Connectを解約する"],[2],
"CGW/ISPを冗長化し、TunnelStateが1未満でアラームを発報して通知する。\nA: 冗長化されない。\nC: 可用性に影響しない。\nD: 無関係。","第2章 VPN冗長化",
`VPCCustomerGateway(c1,"CGW 1 / ISP A","")
VPCCustomerGateway(c2,"CGW 2 / ISP B","")
VPCVPNConnection(v1,"VPN 1","")
VPCVPNConnection(v2,"VPN 2","")
TransitGateway(tgw,"TGW","")
CloudWatch(cw,"TunnelState alarm","")
c1 --> v1
c2 --> v2
v1 --> tgw
v2 --> tgw
v1 ..> cw
v2 ..> cw`),
Q(133,6,"EC2とRDS間の全通信を12か月保存し(90日以降は低頻度アクセス)、vpc-id/subnet-id/tcp-flagsも見たい。最安の構成は?",
["CloudWatch Logsに既定フォーマットで出力する","CloudTrailに出力する","カスタムフォーマットのフローログをS3に出力し、ライフサイクルで90日後に低頻度アクセスへ移行、12か月で削除する","Kinesisに出力する"],[3],
"カスタムフォーマットでvpc-id/subnet-id/tcp-flagsを含められ、S3+ライフサイクルが最安。\nA: 既定フォーマットは項目不足で高い。\nB: 通信を記録しない。\nD: 割高。","第6章 フローログ",
`EC2(ec2,"EC2","")
rectangle "RDS" as rds
SimpleStorageService(s3,"S3 flow logs","IA after 90d / expire 12m")
ec2 --> rds
ec2 ..> s3 : custom format
rds ..> s3`),
Q(134,6,"VPCトラフィックミラーのターゲットにNLBを選んだがパケットが届かない。どうするか。",
["NLBのTCPリスナーに変更する","TLSリスナーを使用する","ALBに変更する","NLBにUDPリスナー(4789)を設定する"],[4],
"ミラートラフィックはVXLAN(UDP 4789)で届くため、NLBにUDPリスナーが必要。\nA,B: TCP/TLSは不可。\nC: ALBはターゲットにできない。","第6章 トラフィックミラーリング",
`EC2(src,"Source EC2","")
ElasticLoadBalancing(nlb,"NLB","UDP 4789 listener")
EC2(an,"Analyzer","")
src --> nlb : VXLAN mirror
nlb --> an`),
Q(135,2,"Direct Connect専用接続(10Gbps)の区間をMACsecで暗号化する手順として正しいものを3つ選択してください。",
["MACsec対応ポートで専用接続を作成する","CKN/CAKのペアを接続に関連付ける","オンプレルーターにも同じCKN/CAKを設定する","VIFでIPsecを設定する","接続をホスト型に変更する","VPCにMACsecを設定する"],[1,2,3],
"MACsec対応接続の作成、CKN/CAKの関連付け、ルーターへの同一キー設定が必要。\nD: IPsecではない。\nE: ホスト型は非対応。\nF: VPC側の設定は無い。","第2章 MACsec",
`rectangle "Customer router\\nCKN/CAK" as r
DirectConnect(dx,"MACsec-capable connection","CKN/CAK")
rectangle "AWS" as a
r --> dx : MACsec
dx --> a`),
Q(136,2,"Cloud WANで、新BUのVPC同士は通信不可、インターネット向けは検査VPCを通す。2つ選択してください。",
["BUセグメントでisolate-attachmentsを有効にする","BUごとにVPCピアリングを設定する","BUセグメントと検査用セグメントの間で、セグメント共有/アクションをポリシーに定義する","全VPCを同一セグメントにする","TGWを追加する"],[1,3],
"isolate-attachmentsで同一セグメント内のVPC間通信を遮断し、検査用セグメントとの共有(ネットワークポリシー)で検査経路を作る。\nB,E: Cloud WANの管理外。\nD: 相互に通信できてしまう。","第2章 Cloud WAN",
`CloudWAN(cw,"Cloud WAN","")
rectangle "BU segment\\nisolate-attachments" as bu
rectangle "Inspection segment" as ins
VPCInternetGateway(igw,"Egress","")
cw --> bu
cw --> ins
bu --> ins : policy
ins --> igw`),
Q(137,4,"AZごとに検査インスタンスが1台だけだと、障害時にトラフィックが途切れる。可用性を高める2つの対応を選択してください。",
["検査インスタンスのサイズを大きくする","AZごとに検査インスタンスを追加する","GWLBのクロスゾーン負荷分散を有効にする","アプライアンスを1AZに集約する","ヘルスチェックを無効にする"],[2,3],
"AZ内に複数台で冗長化し、クロスゾーン負荷分散で他AZのアプライアンスにも振り分けられるようにする。\nA: SPOFは残る。\nD: 単一障害点が増える。\nE: 障害検知が不能に。","第4章 GWLB",
`ElasticLoadBalancing(gw,"GWLB","cross-zone ON")
EC2(a1,"Appliance AZ-a #1","")
EC2(a2,"Appliance AZ-a #2","")
EC2(a3,"Appliance AZ-b","")
gw --> a1
gw --> a2
gw --> a3`),
Q(138,3,"VPC内EC2からオンプレの内部ドメイン(example.internal)を解決しつつ、Secrets ManagerのPrivateLinkエンドポイントも使いたい。どうするか。",
["VPCのDNSホスト名を無効にする","Resolverの転送ルールでexample.internalをオンプレDNSへ転送し、VPCに関連付ける","DHCPオプションセットでオンプレDNSのみに変更する","EC2のresolv.confを手動で書き換える"],[2],
"特定ドメインのみ転送するルールなら、Secrets Managerのプライベート名前解決は維持される。\nA: エンドポイントのプライベートDNSに必要。\nC: AWS内部名が解決できなくなる。\nD: 運用性が低い。","第3章 Resolverルール",
`EC2(ec2,"EC2","")
rectangle "Resolver rule\\nexample.internal" as rr
rectangle "On-prem DNS" as dns
VPCEndpoints(ep,"Secrets Manager endpoint","")
ec2 --> rr
rr --> dns
ec2 --> ep`),
Q(139,4,"同一URLの/management以下はオンプレIPからのみ管理アプリへ振り分け、通常のWebはステートレスにしたい。2つ選択してください。",
["リスナールールでパスと送信元IPを条件に管理用ターゲットグループへ転送する","全ターゲットグループでスティッキーを有効にする","管理用ターゲットグループのみスティッキーを有効にし、Web用は無効にする","SGのみで管理アプリを制御する","NLBに変更する"],[1,3],
"ALBのルール条件でパス(/management/*)と送信元IPを指定し、管理側のみスティッキーを有効にする。\nB: Webがステートレスの要件に反する。\nD: パス単位の振り分けはできない。\nE: L7ルーティング不可。","第4章 ALBリスナールール",
`rectangle "On-prem IP" as op
rectangle "Internet users" as u
ElasticLoadBalancing(alb,"ALB rules","/management + source IP")
EC2(m,"Mgmt TG","sticky ON")
EC2(w,"Web TG","sticky OFF")
op --> alb
u --> alb
alb --> m
alb --> w`),
Q(140,3,"オンプレとAWSの双方向名前解決で、アカウントごとにサブドメインを管理させたい。3つ選択してください。",
["中央のネットワークアカウントにResolverのインバウンド/アウトバウンドエンドポイントを置き、転送ルールをRAMで共有する","各アカウントのEC2にDNSサーバーを導入する","各アカウントのサブドメイン用プライベートホストゾーンを、中央のVPCにも関連付ける","全アカウントでAD Connectorが必須","オンプレとVPC間のネットワーク接続(DX/VPN+TGW)を用意する","パブリックホストゾーンに全レコードを登録する"],[1,3,5],
"中央でResolverを集約・ルール共有し、PHZを中央VPCに関連付け、前提のネットワーク到達性を確保する。\nB: 運用負荷が高い。\nD: 不要。\nF: 公開される。","第3章 ハイブリッドDNS",
`rectangle "On-prem DNS" as dns
rectangle "Central VPC\\nResolver in/out" as c
Route53(phz,"PHZ per account","")
TransitGateway(tgw,"TGW / DX","")
dns <--> tgw
tgw --> c
c --> phz`),
Q(141,3,"複数リージョンのVPC内リソースに共通のサフィックス(aws.example.com)を割り当てたい。どうするか。",
["リージョンごとにホストゾーンを作る","パブリックホストゾーンを使う","VPCごとにDNSを構築する","1つのプライベートホストゾーンを全VPCに関連付け、全リソースのレコードをそこに作成する"],[4],
"プライベートホストゾーンは複数リージョンのVPCに関連付けられる。\nA: ゾーン分割で管理が複雑。\nB: 公開される。\nC: 運用負荷が高い。","第3章 PHZ",
`Route53(phz,"PHZ aws.example.com","")
rectangle "VPC Region 1" as v1
rectangle "VPC Region 2" as v2
phz --> v1 : associated
phz --> v2 : associated`),
Q(142,3,"HPCクラスタのEC2ベースDNSがピーク時に限界である。置き換えたい。どうするか。",
["EC2 DNSを増強する","全ノードにローカルキャッシュのみ置く","Resolverのアウトバウンドエンドポイントとオンプレ向け転送ルールを使い、ノードはデフォルトのVPCリゾルバーを参照して、EC2 DNSを廃止する","VPCのDNS解決を無効にする"],[3],
"VPCリゾルバーはマネージドでスケールし、オンプレ向けはアウトバウンドエンドポイントで転送する。\nA: スケール問題が残る。\nB: 根本解決でない。\nD: 名前解決できなくなる。","第3章 Resolver",
`rectangle "HPC nodes" as n
rectangle "VPC resolver" as r
rectangle "Resolver outbound + rule" as o
rectangle "On-prem DNS" as dns
n --> r
r --> o
o --> dns`),
Q(143,2,"Direct ConnectのMACsecキー(CKN/CAK)が漏えいした疑いがある。対応は?",
["新しいCKN/CAKを作成して接続に関連付け、ルーターのキーも入れ替える","VPNに切り替える","接続を削除する","BGPのMD5を変更する"],[1],
"新しいCKN/CAKを作成して関連付け、旧キーを置き換える。\nB,C: 過剰な対応。\nD: MACsecの鍵とは別物。","第2章 MACsec",
`rectangle "Customer router\\nnew CKN/CAK" as r
DirectConnect(dx,"DX","rotate CKN/CAK")
r --> dx : MACsec`),
Q(144,6,"TGWでドロップされたVPCトラフィックの送信元を自動で遮断したい。どう構成するか。",
["TGWフローログをCloudWatch Logsに出力し、サブスクリプションでLambdaを起動して送信元IPをSNSで通知しつつ、NACLの拒否ルールを追加する","CloudTrailを確認する","手動でNACLを更新する","GuardDutyを有効にする"],[1],
"TGWフローログのドロップ情報をLogsサブスクリプション→Lambdaで処理し、NACLへ拒否ルールを自動追加して通知する。\nB,C: 自動化でない。\nD: TGWのドロップ検知とは別機能。","第6章 TGWフローログ",
`TransitGateway(tgw,"TGW","Flow Logs")
CloudWatch(cw,"CloudWatch Logs","")
Lambda(fn,"Lambda","deny src IP in NACL")
SimpleNotificationService(sns,"SNS","")
tgw --> cw
cw --> fn
fn --> sns`),
Q(145,7,"プライベートサブネットのEC2が、インターネットを経由せずにS3・DynamoDB・SQSを使いたい。どうするか。",
["全てゲートウェイエンドポイントを使う","全てNATゲートウェイを使う","SQSはインターフェイスエンドポイント、S3とDynamoDBはゲートウェイエンドポイントを使う","全てインターフェイスエンドポイントを使う"],[3],
"SQSにはゲートウェイエンドポイントが無くインターフェイス型が必要で、S3/DynamoDBはゲートウェイ型が無料。\nA: SQSは非対応。\nB: インターネット経由になる。\nD: 可能だがコストが高い。","第7章 VPCエンドポイント",
`EC2(ec2,"Private EC2","")
VPCEndpoints(gw,"Gateway endpoint","S3 / DynamoDB")
VPCEndpoints(ifc,"Interface endpoint","SQS")
ec2 --> gw
ec2 --> ifc`),
Q(146,1,"VPCのIPアドレス枯渇を事前に検知したい。どうするか。",
["IPAMでVPC/サブネットのプールを自動インポートして使用率を監視し、しきい値でCloudWatchアラームからSNS通知する","VPCフローログを監視する","毎週手作業で確認する","CloudTrailを分析する"],[1],
"IPAMは使用率メトリクスをCloudWatchに公開し、アラームでSNS通知できる。\nB,D: IP使用率は分からない。\nC: 手動。","第1章 VPC IPAM",
`rectangle "IPAM\\nauto-import" as ipam
CloudWatch(cw,"CloudWatch alarm","usage threshold")
SimpleNotificationService(sns,"SNS","")
ipam --> cw
cw --> sns`),
];
