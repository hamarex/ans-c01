from b_lib import *
c=Chap(5,'ネットワークセキュリティ')

# L1 SG/NACL
l=c.lesson('Security GroupとNACL',['Security Group','NACL','比較と最小権限','ホスト層の保護'])
c.page(l,'Security Group',
UL('[[ENI(インスタンス)単位]]のステートフルFW','[[許可ルールのみ]](拒否ルールは書けない)。ルールに一致しなければ暗黙の拒否','戻り通信は自動で許可(コネクショントラッキング)','送信元/宛先に[[別のSG]]やプレフィックスリストを指定できる','1つのENIに複数SGを関連付け、許可は和集合')+
T(['指定方法','例'],['CIDR','10.0.0.0/16'],['SG参照','アプリ層SGからのみDB許可'],['[[プレフィックスリスト]]','AWS管理(CloudFront、S3等)/カスタム']),
 ox=[('Security Groupには拒否(Deny)ルールを設定できる。',False,'SGは<b class="key">許可ルールのみ</b>。明示的な拒否はNACLで行う。'),
     ('Security Groupはステートフルなので、許可した通信の戻りは別途許可不要である。',True,'<b class="key">ステートフル</b>のため戻りは自動許可される。')])
c.page(l,'ネットワークACL(NACL)',
UL('[[サブネット単位]]の[[ステートレス]]FW。インバウンド/アウトバウンドを個別に定義','ルール番号の小さい順に評価し、最初に一致したもので決定(最後は * で暗黙拒否)','[[許可/拒否]]の両方を記述できる','1サブネットに関連付けられるNACLは1つ','既定のNACLは全許可、カスタムNACLは作成直後は全拒否')+
T(['ケース','必要な設定'],['インバウンドTCP 80を許可','アウトバウンドに[[エフェメラルポート(1024-65535)]]の許可'],['オンプレから届くが戻らない','サブネットからオンプレ向けのアウトバウンド許可を確認(フローログのREJECTで特定)']),
 ox=[('NACLはステートレスのため、インバウンド80を許可してもアウトバウンドの応答ポート許可が必要である。',True,'<b class="key">エフェメラルポート</b>(1024-65535)の送信許可が必要。'),
     ('NACLのルールは、番号が大きい順に評価される。',False,'<b class="key">小さい番号</b>から評価し、最初の一致で決定する。')])
c.page(l,'SGとNACLの比較・最小権限',
T(['項目','Security Group','NACL'],
 ['適用単位','ENI','サブネット'],
 ['状態','ステートフル','[[ステートレス]]'],
 ['ルール種類','許可のみ','[[許可＋拒否]]'],
 ['評価','全ルール評価','番号順・最初の一致'],
 ['主な用途','基本防御','特定IPの明示ブロック、サブネット境界'])+
UL('インターフェイスエンドポイントの共有SG：インバウンドを[[VPC内からのHTTPS(443)]]など必要最小限に絞る','S3のIP範囲JSON手動指定は変更でタイムアウト → [[S3のマネージドプレフィックスリスト]]をSGの送信ルールに指定すれば自動追従','特定IPのブロック要件はNACLのDenyか、WAF/Network Firewall'),
 ox=[('S3のIPアドレス変更に追従するには、SGの送信ルールにS3のマネージドプレフィックスリストを指定する。',True,'<b class="key">マネージドプレフィックスリスト</b>はAWSが更新を反映する。')],
 diagram=D('''
!include <awslib/NetworkingContentDelivery/VPCNetworkAccessControlList>
!include <awslib/NetworkingContentDelivery/VPCEndpoints>
!include <awslib/Compute/EC2Instance>
left to right direction
VPCNetworkAccessControlList(nacl,"NACL","サブネット境界(ステートレス)")
EC2Instance(ec2,"EC2","SG: ステートフル")
VPCEndpoints(ep,"インターフェイスEP","SG: 443のみ許可")
nacl --> ec2 : 許可/拒否
ec2 --> ep : HTTPS 443'''))
c.page(l,'ホスト層の保護(IMDS・Session Manager)',
T(['項目','要点'],
 ['IMDS','[[169.254.169.254]]宛TCP 80。ホストFWで送信全遮断でも、このアドレス宛の送信は例外許可が必要'],
 ['IMDSv2','トークン(PUT)を使う方式。SSRF対策として推奨'],
 ['[[Session Manager]]','SSM Agent＋IAMで、SSH/RDPポート開放・踏み台なしにLinux/Windowsへ接続'],
 ['プライベートサブネット','VPCエンドポイント(ssm、ssmmessages、ec2messages)を用意'])+
UL('ロールベース制御＋操作ログ(S3/CloudWatch Logs)で[[保守負荷を最小化]]','インバウンド22/3389を閉じられる'),
 ox=[('Session Managerを使えば、インバウンドの22/3389を開放せずにEC2へ接続できる。',True,'<b class="key">Session Manager</b>はエージェントからのアウトバウンド接続でセッションを張る。')])

# L2 NFW
l=c.lesson('AWS Network Firewall',['構成要素','ルールエンジン','分散型','集中型','ログ・共有'])
c.page(l,'Network Firewallの構成要素',
UL('VPC向けのマネージド[[ステートフル/ステートレス]]FW・IPS(Suricata互換)','[[ファイアウォールエンドポイント]](専用サブネットに配置)を経由させて検査','構成：ファイアウォール → [[ファイアウォールポリシー]] → ルールグループ','自動スケール、AZ単位でエンドポイントを置く','ドメインフィルタ(許可/拒否リスト)・Suricataルール・TLS検査に対応')+
T(['要素','役割'],['ファイアウォール','VPC＋サブネット(AZ)に配置'],['ポリシー','エンジンの順序・既定アクションなどを束ねる'],['ルールグループ','ステートレス/ステートフルの再利用単位']),
 ox=[('Network Firewallのトラフィックは、ファイアウォールエンドポイントを経由するようルーティングして検査する。',True,'<b class="key">ファイアウォールエンドポイント</b>をルートの宛先にして経路を制御する。')])
c.page(l,'ステートレスとステートフル',
T(['エンジン','評価','アクション'],
 ['[[ステートレス]]','パケット単位・5タプル、先に評価','Pass/Drop/[[ステートフルへ転送]]'],
 ['[[ステートフル]]','接続状態・ドメイン・Suricata','Pass/Drop/Alert'])+
UL('ポリシーで「ステートレス既定アクション」と、ステートフルのルール評価順序(デフォルト順/[[厳密順序]])を指定','HTTPS SNI/HTTPホストによる[[ドメインリスト]]で送信フィルタリングができる','HOME_NET変数が内部とみなすCIDRを決める(既定は配置VPCのCIDR)'),
 ox=[('ステートレスエンジンはパケット単位で評価し、ステートフルエンジンへ転送するアクションも選べる。',True,'ステートレスは<b class="key">ステートフルへ転送</b>(forward to stateful)が選べる。')])
c.page(l,'分散型デプロイ(各VPCに配置)',
UL('各VPCにファイアウォール用サブネットを作り、そこへエンドポイントを置く','[[ルートテーブルをFWエンドポイント経由]]に更新(再構築不要)','VPC数が少なく固定、ピアリング構成のままIPSを追加したい場合に適する','プライベートEC2の送信フィルタ：NAT GWの出力をFWエンドポイントへ → IGW')+
T(['経路','ルート'],
 ['ワークロード→NAT','NATサブネットへ(プライベートRT: 0.0.0.0/0→NAT GW)'],
 ['NAT→インターネット','NATサブネットRT: 0.0.0.0/0 → [[FWエンドポイント]]'],
 ['FW→IGW','FWサブネットRT: 0.0.0.0/0 → [[IGW]]'],
 ['戻り(IGW着信)','IGWエッジRTでNAT宛をFWエンドポイントへ'])+P('各エンドポイントはAZ単位。AZ障害を考え、AZごとに配置する。'),
 ox=[('各VPCにNetwork Firewallを分散配置し、ルートテーブルを更新すれば、VPCピアリング構成を変えずに侵入防止を追加できる。',True,'<b class="key">分散型</b>は既存構成を残したまま各VPCへ追加できる。')],
 diagram=D('''
!include <awslib/NetworkingContentDelivery/VPCNATGateway>
!include <awslib/SecurityIdentityCompliance/NetworkFirewall>
!include <awslib/NetworkingContentDelivery/VPCInternetGateway>
!include <awslib/Compute/EC2Instance>
!include <awslib/General/Internet>
left to right direction
EC2Instance(ec2,"プライベートEC2","")
VPCNATGateway(nat,"NAT GW","パブリックサブネット")
NetworkFirewall(fw,"FWエンドポイント","FWサブネット")
VPCInternetGateway(igw,"IGW","")
Internet(i,"インターネット","")
ec2 --> nat
nat --> fw : 0.0.0.0/0
fw --> igw : 0.0.0.0/0
igw --> i'''))
c.page(l,'集中型デプロイ(TGW＋検査VPC)',
UL('TGWの先に[[検査VPC]]を置き、全VPC間・境界通信を集約検査','検査VPCの[[全AZ]]にファイアウォールエンドポイントを置く','TGWの検査VPCアタッチメントで[[アプライアンスモード]]を有効にし、往復を同一AZに固定','TGWルートテーブルを[[2つ]]に分ける(スポーク用: 0.0.0.0/0→検査VPC、検査用: 各スポークへ伝播)','HOME_NETに[[自社CIDR]](全スポーク)を設定して内部通信を正しく判定','中央ログで全通信のDPIを記録')+
T(['TGW RT','関連付け','経路'],['スポークRT','スポークVPC','0.0.0.0/0 → 検査VPC'],['検査RT','検査VPC','各スポークCIDR(伝播)']),
 ox=[('集中型検査では、TGWの検査VPCアタッチメントでアプライアンスモードを有効にして経路の対称性を保つ。',True,'<b class="key">アプライアンスモード</b>でAZ間の非対称ルーティングによるドロップを防ぐ。'),
     ('集中型検査のHOME_NETには、VPCの自CIDRだけでなく全スポークのCIDRを含めるのが望ましい。',True,'<b class="key">HOME_NET</b>が内部ネットワークを定義するため。')],
 diagram=D('''
!include <awslib/NetworkingContentDelivery/VPCVirtualprivatecloudVPC>
!include <awslib/NetworkingContentDelivery/TransitGateway>
!include <awslib/SecurityIdentityCompliance/NetworkFirewall>
!include <awslib/NetworkingContentDelivery/VPCInternetGateway>
left to right direction
VPCVirtualprivatecloudVPC(a,"スポークVPC A","")
VPCVirtualprivatecloudVPC(b,"スポークVPC B","")
TransitGateway(tgw,"Transit Gateway","スポークRT/検査RT")
NetworkFirewall(fw,"検査VPC FWエンドポイント","全AZ・アプライアンスモード")
VPCInternetGateway(igw,"IGW","")
a --> tgw
b --> tgw
tgw --> fw : 0.0.0.0/0
fw --> tgw : 検査後
fw --> igw'''))
c.page(l,'ログ・共有・ルール管理',
T(['項目','要点'],
 ['ログ種別','[[アラートログ]]・[[フローログ]]・TLSログ(ステートフルエンジン分)'],
 ['送信先','S3、CloudWatch Logs、Data Firehose'],
 ['ポリシー共有','[[AWS RAM]]でOrganization内の他アカウントへポリシー/ルールグループを共有'],
 ['可変IPの追従','VPCの[[プレフィックスリスト]]をルールグループから参照'])+
UL('50アカウントで共通のWebフィルタ：管理アカウントで一元作成しRAMで共有し、ポリシー数を最小化','Auto Scalingで変動するIPはプレフィックスリスト参照で保守不要','DROP/ALERT詳細と全フローはログ設定で確認。ステートレスエンジンは個別のログ送信先を持たない(カスタムアクションのメトリクスで把握)'),
 ox=[('Network Firewallのポリシーやルールグループは、AWS RAMで他アカウントと共有できる。',True,'<b class="key">AWS RAM</b>で共有し、ポリシー数と管理を削減できる。'),
     ('Network FirewallのルールグループからVPCのプレフィックスリストを参照できる。',True,'<b class="key">プレフィックスリスト</b>を参照すればIP変更に自動追従する。')])

# L3 WAF/Shield/FM/DNS FW
l=c.lesson('WAF・Shield・Firewall Manager・DNS Firewall',['WAF','WAFログ','Shield','Firewall Manager','DNS Firewall'])
c.page(l,'AWS WAF',
UL('L7のWebアプリケーションFW。[[Web ACL]]にルール/ルールグループを定義','SQLi・XSS・IPレート制限・Bot制御・[[マネージドルールグループ]]','アクション：Allow/Block/[[Count]]/CAPTCHA/Challenge')+
T(['関連付け対象','可否'],['CloudFront(Web ACLはus-east-1)','可'],['[[ALB]]','可'],['API Gateway(REST)、AppSync、Cognito等','可'],['[[NLB]]','{{ひっかけ}}：不可'])+
UL('SQLi対策の基本：SQLiルールを含むWeb ACLを作成しALBに関連付け','WAFを使いつつ全区間暗号化：ALBでTLS終端→ターゲットへ再暗号化(WAFはALBで検査するため)'),
 ox=[('AWS WAFのWeb ACLをNLBに関連付けられる。',False,'WAFはALB/CloudFront/API Gatewayなど。<b class="key">NLBは非対応</b>。'),
     ('ALBの手前で暗号化通信を検査させるには、ALBでTLSを終端し、必要ならターゲットへ再暗号化する。',True,'WAFはL7で内容を見るため<b class="key">ALBでTLS終端</b>が前提。')],
 diagram=D('''
!include <awslib/General/Users>
!include <awslib/SecurityIdentityCompliance/WAF>
!include <awslib/NetworkingContentDelivery/ElasticLoadBalancingApplicationLoadBalancer>
!include <awslib/Compute/EC2Instance>
left to right direction
Users(u,"クライアント","")
ElasticLoadBalancingApplicationLoadBalancer(alb,"ALB","TLS終端→再暗号化")
WAF(w,"AWS WAF","SQLi等のWeb ACL")
EC2Instance(ec2,"EC2","HTTPS")
u --> alb : HTTPS
w ..> alb : 関連付け
alb --> ec2 : HTTPS'''))
c.page(l,'WAFログと分析',
T(['送信先','リソース名の制約','分析'],
 ['S3','バケット名が [[aws-waf-logs-]] で始まる','[[Athena]]で分析'],
 ['CloudWatch Logs','ロググループ名 aws-waf-logs-*','Logs Insights'],
 ['Data Firehose','ストリーム名 aws-waf-logs-*','OpenSearch等へ'])+
UL('CloudFrontに付けたWAFの検知(ブロック・Count)を分析するなら、[[WAFのログ設定]]を有効化し、S3出力＋Athena','ALBアクセスログには[[WAFのルールID等は含まれず]]、WAF評価の詳細は不足する','サンプリング済みリクエストはコンソールで短期間のみ確認可'),
 ox=[('WAFが検知した攻撃の詳細な分析には、WAFのログ設定を有効にしてS3等へ出力する。',True,'<b class="key">WAFログ</b>はルールIDやアクションを含む。S3＋Athenaで集計できる。')])
c.page(l,'AWS Shield',
T(['項目','Standard','Advanced'],
 ['料金','[[無料]]・自動','[[有料]](月額＋データ転送、1年契約)'],
 ['対象攻撃','L3/L4の一般的DDoS','大規模L3/4/7、高度な検知'],
 ['対象リソース','全AWS顧客','CloudFront、Route 53、Global Accelerator、ALB/NLB、EIP'],
 ['追加機能','-','[[SRT]]支援、[[費用保護]]、WAF追加費用なしのアプリ層緩和'])+
UL('医療等で「転送中暗号化＋クラウド内検査＋DDoS対策(費用保護含む)」：MACsec対応のDX＋GWLB＋第三者FW＋[[Shield Advanced]]','L7のDDoSにはShield Advanced＋WAF'),
 ox=[('Shield Advancedには、DDoSによる請求急増に対する費用保護がある。',True,'<b class="key">費用保護</b>はShield Advancedの特典。'),
     ('Shield Standardは追加料金なしですべてのAWS顧客に自動適用される。',True,'<b class="key">Standard</b>は無償で常時有効。')])
c.page(l,'AWS Firewall Manager',
UL('Organizations全体のFW設定を[[一元管理・自動適用]]。新規アカウント/リソースにも自動展開','ポリシー種別：WAF、Shield Advanced、[[Security Group(共通/監査/使用状況)]]、Network Firewall、DNS Firewall、NACL')+
T(['前提(50超アカウント等)','内容'],
 ['AWS Organizations','全機能有効の組織にアカウントを参加'],
 ['[[Firewall Manager管理者]]','管理アカウントが指定'],
 ['[[AWS Config]]','全アカウント・全対象リージョンで有効化'])+
UL('チームの自律性を保ちつつ、SGの過剰許可(0.0.0.0/0等)を[[監査ポリシー]]で検出・修復','NFWとWAFのポリシーも1か所で集中管理 → 運用効率が最も高い'),
 ox=[('Firewall Managerを使うには、対象アカウントでAWS Configを有効にする必要がある。',True,'<b class="key">AWS Config</b>がリソース評価の前提。'),
     ('Firewall Managerは、SGの過剰許可を検出する監査ポリシーを設定できる。',True,'SGの<b class="key">監査ポリシー</b>でルールの逸脱を検出・修復する。')])
c.page(l,'Route 53 Resolver DNS Firewall',
UL('VPCからの[[DNSクエリ]]をフィルタ(Route 53 Resolver経由の名前解決が対象)','ドメインリスト：[[マネージドドメインリスト]](マルウェア、ボットネットC&C、AWS脅威リスト)とカスタム','アクション：ALLOW/ALERT/BLOCK(NODATA・NXDOMAIN・OVERRIDE)')+
T(['設定','挙動'],['[[フェイルクローズ]](既定)','DNS Firewallが判定不能だとクエリ失敗'],['[[フェイルオープン]]','判定不能時もDNS解決を継続(可用性優先)'])+
UL('EC2からボットネットC&Cへの通信対策：マネージドリスト(ボットネット)をBLOCK','複数アカウントへの配布はFirewall Managerで一元化'),
 ox=[('DNS Firewallが応答できない場合も名前解決を継続させたいときは、VPCのフェイルオープンを有効にする。',True,'<b class="key">フェイルオープン</b>で可用性を優先できる(既定はフェイルクローズ)。')],
 diagram=D('''
!include <awslib/Compute/EC2Instance>
!include <awslib/NetworkingContentDelivery/Route53ResolverDNSFirewall>
!include <awslib/NetworkingContentDelivery/Route53Resolver>
left to right direction
EC2Instance(ec2,"EC2","DNSクエリ")
Route53ResolverDNSFirewall(fw,"DNS Firewall","ボットネットC&Cリスト → BLOCK")
Route53Resolver(r,"Route 53 Resolver","")
ec2 --> fw
fw --> r : 許可されたクエリ'''))

# CT
c.ct('SG/NACL','原因と対処を1つ選択してください。','NACLでインバウンドTCP 80を許可したが、クライアントへ応答が届かない。アウトバウンドの許可ルールは設定していない。',
 ['アウトバウンドにエフェメラルポート(1024-65535)の許可ルールを追加する','Security Groupのインバウンドを削除する','NACLのルール番号を大きくする','IGWを再作成する'],1,
 'NACLはステートレスで戻り通信も別途許可が必要。クライアントの一時ポート(1024-65535)宛のアウトバウンドを許可する。','NACL')
c.ct('SG/NACL','最も運用負荷が少ない方法を選択してください。','S3のIPアドレスJSONからSGの送信ルールを作成していたが、S3のIP変更で接続がタイムアウトした。',
 ['S3のマネージドプレフィックスリストをSGの送信ルールに指定する','IPの変更を毎週手動で反映する','NACLで0.0.0.0/0へ全許可する','SGを削除する'],1,
 'AWS管理のプレフィックスリストはIP変更を自動反映する。','SGとNACLの比較・最小権限')
c.ct('SG/NACL','要件を満たす設定を選択してください。','ホストFWで送信を全遮断したEC2からIMDSを利用したい。',
 ['169.254.169.254宛のTCP 80のアウトバウンドを許可する','0.0.0.0/0のTCP 22を許可する','10.0.0.0/8宛の全トラフィックを許可する','UDP 53のみ許可する'],1,
 'IMDSはリンクローカルの169.254.169.254:80で提供される。このアドレス宛の送信が必要。','IMDS')
c.ct('Network Firewall','最も適切な構成を選択してください。','プライベートEC2からのインターネット向け送信をNetwork Firewallでフィルタしたい。NAT GWを使用している。',
 ['FW専用サブネットを作り、NAT GWの出力をFWエンドポイント経由でIGWへ流すルートにする','NACLでFWを指定する','SGにFWのIDを追加する','VPCピアリングを追加する'],1,
 'FW専用サブネットのエンドポイントをルート宛先にし、NATサブネットRT→FWエンドポイント、FWサブネットRT→IGWの順に設定する。','分散型デプロイ')
c.ct('Network Firewall','TGWによる集中型検査の構成として適切なものを選択してください。(3つ選択)','複数VPCの通信をNetwork Firewallで集中検査する。',
 ['検査VPCの全AZにファイアウォールエンドポイントを配置する','HOME_NETに自社CIDRを設定する','TGWルートテーブルを2つに分けて検査VPC経由にする','各スポークVPCのIGWを検査VPCに接続する','SGで検査を代替する','検査VPCアタッチメントのアプライアンスモードを無効にする'],[1,2,3],
 '全AZ配置・HOME_NET設定・TGWRT分離が集中型の要点。アプライアンスモードは有効にする。IGWはVPC間で共有できない。','集中型デプロイ')
c.ct('Network Firewall','最も適切な方法を選択してください。(3つ選択)','50のアカウントで共通のWebフィルタを適用し、ポリシー数を最小化したい。',
 ['管理アカウントでポリシーを一元作成する','AWS RAMでOrganization内に共有する','各アカウントで同一ポリシーを手作業で複製する','共有先のアカウントでポリシーを利用する','アカウントごとに別のルールグループを作る'],[1,2,4],
 '一元作成＋RAM共有＋共有先での利用で重複を避けられる。手作業複製は管理負荷が高い。','ログ・共有・ルール管理')
c.ct('WAF','要件を満たす構成を選択してください。','公開アプリをWebリクエスト攻撃から守り、通信をエンドツーエンドで暗号化する。',
 ['ALBにWAFを関連付け、ALBでTLS終端しターゲットへ再暗号化する','NLBにWAFを関連付けTCPパススルーにする','GWLBにWAFを関連付ける','Network FirewallのステートレスルールでTLSを検査する'],1,
 'WAFはALB/CloudFront等に関連付ける。NLBは対象外。ALBで終端して再暗号化すればWAF検査と暗号化を両立できる。','AWS WAF')
c.ct('WAF','要件を満たす手順を選択してください。(3つ選択)','SQLインジェクション対策をALBに適用する。',
 ['SQLiルールを含むWeb ACLを作成する','Web ACLをALBに関連付ける','WAFログを有効化して分析可能にする','Web ACLをNLBに関連付ける','NACLでSQL文をブロックする'],[1,2,3],
 'Web ACLの作成と関連付けが基本で、ログ有効化で検知を分析できる。NLBは関連付け不可、NACLはL7を見ない。','AWS WAF')
c.ct('Firewall Manager','Firewall Managerで組織の50超アカウントを管理するための手順を選択してください。(3つ選択)','',
 ['AWS Organizationsで組織にアカウントを参加させる','Firewall Manager管理者アカウントを指定する','全アカウント・対象リージョンでAWS Configを有効化する','各アカウントにIAMユーザーを共有する','アカウントごとにWAFを手作業設定する','NLBを作成する'],[1,2,3],
 'Organizations＋管理者アカウント指定＋AWS Config有効化がFirewall Managerの前提。','Firewall Manager')
c.ct('DNS Firewall','要件を満たす設定を選択してください。','EC2発のボットネットC&C通信を防ぎ、DNS Firewallの障害時にも名前解決は継続させたい。',
 ['マネージドドメインリスト(ボットネットC&C)をBLOCKし、VPCのフェイルオープンを有効にする','NACLで全DNSを遮断する','SGでUDP 53を拒否する','Shield Advancedを有効にする'],1,
 'DNS Firewallのマネージドリストでブロックし、フェイルオープンで障害時も解決を継続する。','DNS Firewall')
