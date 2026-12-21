from helpers import *

TITLE = "監視・ログ・トラブルシュート"
LESSONS = []

# ---------- L01 VPCフローログ ----------
L = ("VPCフローログ", [])
LESSONS.append(L)
L[1].append(dict(t="フローログの基本", h=
"""<p>VPC内ENIの<b>IPトラフィックのメタデータ</b>（ペイロードは含まない）を記録する機能。</p>
<h5>取得範囲と出力先</h5>"""
+tbl([["項目","内容"],
["作成レベル","**VPC / サブネット / ENI**（上位で作ると配下ENIすべて対象）"],
["出力先","CloudWatch Logs / S3 / Data Firehose"],
["フィルタ","ACCEPT / REJECT / ALL"],
["集約間隔","1分 または 10分（既定10分）"],
["変更","**作成後に設定は変更不可**（削除→再作成）"]])
+"""<ul><li>ENIに流れるトラフィックのログ。ELB・NAT GW・TGWアタッチメント・エンドポイントのENIも対象</li>
<li>パケット本体は見えない → 中身が必要なら<b class="key">Traffic Mirroring</b></li></ul>""",
ox=[("VPCフローログはパケットのペイロード先頭部分も記録できる。",False,"記録されるのはメタデータ（IP・ポート・バイト数・ACCEPT/REJECT等）のみ。ペイロードが必要なら<b class=\"key\">Traffic Mirroring</b>を使う。"),
    ("フローログは作成後にログ形式を編集できないため、変更するには削除して再作成する。",True,"作成後に変更できないのでレコード形式を変えたい場合は新規作成する。")]))
L[1].append(dict(t="記録されないトラフィック", h=
"""<p>フローログの<b>対象外</b>は頻出。</p>"""
+tbl([["記録されない通信"],
["**Amazon DNSサーバー**（VPCリゾルバ）宛のDNS通信（独自DNSサーバー宛は記録される）"],
["Windowsライセンス認証の通信"],
["インスタンスメタデータ（169.254.169.254）"],
["Amazon Time Sync（169.254.169.123）"],
["**DHCP**トラフィック"],
["デフォルトVPCルーターの予約IP宛"],
["VPCエンドポイントのENI ⇔ NLB間の通信"],
["ミラーリングされたトラフィック"]])
+"""<ul><li>DNSの可視化は<b class="key">Route 53 Resolverクエリログ</b>を使う</li>
<li>ARPも対象外（L3以上のIPトラフィックのみ）</li></ul>""",
ox=[("Amazon提供DNSサーバー（VPCリゾルバ）宛のDNSクエリはフローログに記録されない。",True,"VPCリゾルバ宛はフローログ対象外。DNS解析にはResolverクエリログを使う。")]))
L[1].append(dict(t="レコード形式とカスタムフィールド", h=
"""<h5>既定形式（v2）</h5>
<p>version / account-id / interface-id / srcaddr / dstaddr / srcport / dstport / protocol / packets / bytes / start / end / action / log-status</p>
<h5>カスタム形式で追加できる主なフィールド</h5>"""
+tbl([["フィールド","用途"],
["**pkt-srcaddr / pkt-dstaddr**","パケット上の本来の送信元/宛先IP。NAT GW・セカンダリIP・EKS Pod等で元のIPを確認"],
["vpc-id / subnet-id / instance-id","どのリソースか特定"],
["**tcp-flags**","SYN/FIN/RST。接続確立失敗やRSTの切り分け"],
["flow-direction / traffic-path","方向・出口経路（IGW/VGW/ピアリング等）"],
["az-id / type","AZ・IPv4/IPv6"]])
+"""<ul><li><b class="trap">ひっかけ</b>：<code>srcaddr/dstaddr</code> は「ENIのプライマリIP」。NAT GWのENIでは変換後アドレスになる</li>
<li>EKSのPod間通信は<b class="key">pkt-srcaddr/pkt-dstaddr</b>入りのカスタム形式を、対象ノードのENIに絞って作成</li></ul>""",
ox=[("NAT GWのENIでフローログを取ると、srcaddrには常に元のEC2のIPが記録される。",False,"srcaddrはNAT GWのIP（変換後）になる。元のIPは<b class=\"key\">pkt-srcaddr</b>を含むカスタム形式で確認する。"),
    ("セカンダリプライベートIP宛のトラフィックの本来の宛先は pkt-dstaddr で確認できる。",True,"dstaddrはプライマリIPが出るため、実際の宛先はpkt-dstaddrで見る。")]))
L[1].append(dict(t="分析方法とコスト設計", h=
"""<h5>出力先ごとの分析</h5>"""
+tbl([["出力先","分析","向き"],
["CloudWatch Logs","**Logs Insights**でクエリ、メトリクスフィルタ＋アラーム","即時検索・アラート"],
["S3","**Athena**（パーティション連携）、ライフサイクルで低頻度/Glacierへ","長期保管・低コスト"],
["Data Firehose","OpenSearch/外部SIEMへ転送","検索・可視化基盤"]])
+"""<ul><li>長期（例：12か月）保存＋コスト重視 → <b class="key">S3出力＋ライフサイクル</b>＋カスタム形式</li>
<li>不審通信の送信元特定：拒否リストIP宛の flows を Logs Insights で検索</li>
<li>NATゲートウェイ使用量増の原因：<b class="key">NAT GWのENI</b>でフローログ → Insights または Athena で上位の送信元/宛先を集計</li>
<li>旧ポート利用の洗い出し：ダウンタイムなしでフローログを取得しポートで集計</li></ul>""",
ox=[("S3に出力したフローログは、Athenaで分析できる。",True,"S3＋Athenaは長期・大量ログ向けの定番。ライフサイクルで保管コストも下げられる。")]))
L[1].append(dict(t="Transit Gateway フローログ", h=
"""<p>TGWを通る通信を記録。VPCフローログだけではTGW内でのドロップが見えないため有効。</p>"""
+tbl([["項目","内容"],
["対象","**TGW全体 または アタッチメント**単位"],
["出力先","CloudWatch Logs / S3 / Data Firehose"],
["主な情報","送信元・宛先、**パケットドロップ数（blackhole等）**、tgw-attachment-id、AZ"]])
+"""<ul><li>ドロップ通信を検知 → CloudWatch Logs → Lambda → SNS通知／NACL自動作成といった自動遮断も可能</li>
<li>リージョン間は<b class="key">TGWピアリング</b>＋各リージョンでフローログを有効化</li></ul>""",
ox=[("Transit Gatewayのフローログは、アタッチメント単位でも有効化できる。",True,"TGW単位またはアタッチメント単位で作成できる。")]))

# ---------- L02 各種ログ ----------
L = ("DNS・ファイアウォール・LBのログ", [])
LESSONS.append(L)
L[1].append(dict(t="Route 53 Resolverクエリログ", h=
"""<p>VPC内リソースが行った**DNSクエリ**を記録（**VPCリゾルバ経由**が対象）。</p>"""
+tbl([["項目","内容"],
["関連付け","VPC単位。RAMで他アカウントのVPCにも共有可"],
["出力先","CloudWatch Logs / S3 / Data Firehose"],
["用途","マルウェアのC2通信調査、SIEM連携（多数のWorkSpacesの通信把握など）"]])
+"""<ul><li>フローログでは見えない<b class="key">DNS通信の可視化</b>はクエリログ</li>
<li>パブリックホストゾーンのクエリ数は CloudWatch の <b class="key">AWS/Route53 名前空間の DNSQueries</b></li>
<li>パブリックゾーンのクエリログはCloudWatch Logs（us-east-1）へ出力</li></ul>""",
ox=[("パブリックホストゾーンへのクエリ数は、CloudWatchのDNSQueriesメトリクスで確認できる。",True,"AWS/Route53名前空間のDNSQueriesで把握できる。")]))
L[1].append(dict(t="AWS Network Firewall のログ", h=
"""<p>ログは2種類。<b>両方有効化</b>しないと全体像が取れない。</p>"""
+tbl([["ログ種別","内容"],
["**アラートログ**","アクションが alert / drop / reject のルールに一致した通信"],
["**フローログ**","ファイアウォールを通過した全トラフィック（Netflow形式）"]])
+"""<ul><li>出力先：S3 / CloudWatch Logs / Data Firehose</li>
<li>OpenSearchへ最短で届ける → <b class="key">Data Firehose</b>（宛先OpenSearch）を作成し、ログ送信先に指定</li>
<li>全通信の監査＋アラート → アラートログとフローログの両方を出力</li></ul>""",
ox=[("Network Firewallを通る全トラフィックの記録には、アラートログだけで足りる。",False,"アラートログは一致した通信のみ。全通信はフローログが必要で、監査には両方を有効にする。")]))
L[1].append(dict(t="ELBアクセスログ", h=
"""<p>L7の詳細（URL・ステータス・遅延・クライアントIP）は<b>ELBアクセスログ</b>で取る。フローログにはL7情報がない。</p>"""
+tbl([["項目","内容"],
["ALB","アクセスログを<b class=\"key\">S3</b>へ出力（CloudWatch Logs直接出力は不可）"],
["主な項目","client:port、target:port、各処理時間、elb_status_code、target_status_code、user_agent、request、error_reason"],
["分析","**Athena**でS3上のログをSQL検索"],
["Lambdaターゲット","同様にS3へ。エラーはAthenaで検索"],
["NLB","アクセスログは**TLSリスナーのみ**対象（S3）"]])
+"""<ul><li>WAFが検知した攻撃の分析は本来<b class="key">WAFログ</b>（CloudWatch Logs/S3/Firehose、ログ名は <code>aws-waf-logs-</code> 始まり）が自然</li></ul>""",
ox=[("ALBのアクセスログの出力先はS3で、Athenaで分析できる。",True,"S3へ出力され、Athenaでクエリするのが標準。"),
    ("ALBのリクエストパスやレスポンスコードはVPCフローログで確認できる。",False,"フローログはL3/L4のメタデータのみ。L7情報はALBアクセスログ。")]))
L[1].append(dict(t="ログ選択の整理", h=
"""<p>「何を見たいか」で選ぶ。</p>"""
+tbl([["見たいもの","使うもの"],
["IP/ポート単位の通信可否・量","**VPCフローログ**"],
["DNSクエリ","**Resolverクエリログ**"],
["HTTPパス・ステータス","**ALBアクセスログ**"],
["ペイロード（パケット中身）","**Traffic Mirroring**"],
["APIによる設定変更の履歴","**CloudTrail**"],
["設定の変更履歴・準拠","**AWS Config**"],
["脅威検知","**GuardDuty**"]])
+"""<ul><li>GuardDutyはフローログ/DNSログ/CloudTrailを<b class="key">独立して取得</b>・分析する（自前でフローログを有効にする必要なし）</li></ul>""",
ox=[("GuardDutyを使うには、事前に自分でVPCフローログを有効化しておく必要がある。",False,"GuardDutyは内部で独立にフローログ・DNSログ等を分析するため不要。")]))

# ---------- L03 パケット/経路分析 ----------
L = ("Traffic Mirroring・経路分析", [])
LESSONS.append(L)
diag_tm = """@startuml
!include <awslib/AWSCommon>
!include <awslib/Compute/all.puml>
!include <awslib/NetworkingAndContentDelivery/all.puml>
rectangle "本番VPC" {
  EC2(src, "ミラーソース\\n(Nitro EC2のENI)", " ")
}
rectangle "監視VPC / 監視アカウント" {
  ELBNetworkLoadBalancer(nlb, "NLB\\nUDP 4789リスナー", " ")
  EC2(tool1, "分析ツール(ASG)", " ")
  EC2(tool2, "分析ツール(ASG)", " ")
}
src -right-> nlb : VXLAN (UDP 4789)
nlb --> tool1
nlb --> tool2
@enduml"""
L[1].append(dict(t="Traffic Mirroring の仕組み", h=
"""<p>ENIのトラフィックを<b>コピー</b>して別ターゲットへ送り、ペイロードまで分析する。</p>"""
+tbl([["要素","内容"],
["ソース","ENI（Nitroインスタンス等）。複数指定可"],
["ターゲット","ENI / **NLB** / Gateway Load Balancerエンドポイント"],
["フィルタ","方向・プロトコル・CIDR・ポートで絞る"],
["転送方式","**VXLAN（UDP 4789）**でカプセル化"],
["パケット長","truncate可（先頭Nバイトのみ）"]])
+"""<ul><li>別VPC・別アカウントのターゲットへも送れる（ピアリング/TGW経由・RAM共有）→ 本番にログインさせずベンダー調査</li>
<li>ミラーされたパケットは<b class="key">フローログに記録されない</b></li></ul>""",
d=diag_tm,
ox=[("Traffic Mirroringはミラー先にVXLAN（UDP 4789）でパケットを送る。",True,"VXLANカプセル化のUDP 4789。NLBターゲット時は<b class=\"key\">UDPリスナー</b>が必要。")]))
L[1].append(dict(t="Traffic Mirroring の設計・トラブル", h=
"""<h5>ターゲット選択</h5>"""
+tbl([["ターゲット","特徴"],
["ENI","単一ツール。スケール/冗長なし"],
["**NLB**","ASG配下の分析ツールで**スケール・高可用**。UDPリスナー(4789)必須"],
["GWLBエンドポイント","アプライアンス型ツールへ"]])
+"""<h5>届かない/欠落するとき</h5>
<ul><li>NLBにUDPリスナー・SG/NACLでUDP 4789許可があるか</li>
<li>**IAM権限**不備でセッション作成できていない</li>
<li>急増時はNLBやターゲットの<b class="key">ウォームアップ/容量不足</b>で一部ドロップ</li>
<li>ミラートラフィックはソースENIの帯域を消費する</li></ul>
<p>例：EC2発のTCP通信の先頭8バイトまで取得→ ソースにEC2、パケット長を制限して送信し、CloudWatch Logs等で分析（<b class="trap">ひっかけ</b>：フローログではペイロード不可）。</p>""",
ox=[("ミラー先にNLBを使うとき、TCPリスナーを作成すれば受信できる。",False,"ミラーはVXLAN(UDP 4789)なので<b class=\"key\">UDPリスナー</b>が必要。")]))
diag_ra = """@startuml
!include <awslib/AWSCommon>
!include <awslib/Compute/all.puml>
!include <awslib/NetworkingAndContentDelivery/all.puml>
VPCInternetGateway(igw, "IGW", " ")
EC2(ec2, "EC2 (宛先)", " ")
rectangle "Reachability Analyzer\\n(設定を解析・パケット非送信)" as ra
ra .right.> igw : 送信元
ra .right.> ec2 : 宛先:443
igw -right-> ec2 : SG/NACL/ルートを評価
@enduml"""
L[1].append(dict(t="VPC Reachability Analyzer", h=
"""<p>送信元〜宛先の<b>設定ベース</b>の到達性分析。<b>実パケットは送らない</b>。</p>"""
+tbl([["項目","内容"],
["対象","EC2/ENI/IGW/VGW/TGWアタッチメント/ピアリング/エンドポイント/ALB・NLB 等"],
["評価","ルートテーブル・SG・NACL・TGWルート等"],
["結果","到達可（Reachable）/不可。不可なら**阻害コンポーネント**を表示"],
["範囲","同一リージョン、Organizations連携でクロスアカウント可"]])
+"""<ul><li>変更のたびに自動検証：<b class="key">EventBridge</b>（SG/NACL/ルート変更イベント）→ Lambdaで分析開始 → 失敗なら<b class="key">SNS</b>通知</li>
<li>到達可でも実通信はOSファイアウォールやアプリ設定で失敗し得る（<b class="trap">ひっかけ</b>：VPC設定のみ評価）</li></ul>""",
d=diag_ra,
ox=[("Reachability Analyzerは実際にテストパケットを流して疎通確認する。",False,"設定を解析するだけでパケットは送らない。OSファイアウォールやアプリは評価されない。"),
    ("Reachability Analyzerの実行をEventBridge＋Lambdaで自動化できる。",True,"変更イベントを契機にLambdaから分析を開始し、結果に応じてSNS通知できる。")]))
L[1].append(dict(t="Network Manager とルート分析", h=
"""<p><b>Network Manager</b>はTGWを含むグローバルネットワークの可視化・監視基盤。</p>"""
+tbl([["機能","内容"],
["**ルートアナライザー**","TGWルートテーブル上の送信元→宛先の経路を分析（消えたルート/ブラックホール特定）。SG/NACLは対象外"],
["**インフラストラクチャパフォーマンス**","リージョン/AZ間レイテンシを**CloudWatchへ公開**（長期収集）"],
["イベント","トポロジー変更・ルート変更・BGPルート更新を**EventBridge**へ"],
["トポロジー","TGW・DX・VPN・SD-WANを一元表示"]])
+"""<h5>TGW越しの疎通不可の切り分け順</h5>
<ul><li>① ルートアナライザー/Reachability AnalyzerでTGW・VPCのルートを確認</li>
<li>② VPCルートテーブル（TGW向け）・TGWルート伝播/関連付け</li>
<li>③ <b class="key">フローログのREJECT</b>でSG/NACLを確認</li></ul>
<ul><li>DX経由の新規ルート広告の通知 → Network ManagerイベントをEventBridge/CloudWatch経由で通知</li></ul>""",
ox=[("Network Managerのルートアナライザーは、SGやNACLの許可状況も評価する。",False,"TGWルート上の経路分析が対象。SG/NACLはReachability Analyzerやフローログで確認する。")]))

# ---------- L04 CloudWatch/Config/自動化 ----------
L = ("CloudWatch・Config・自動修復", [])
LESSONS.append(L)
L[1].append(dict(t="NAT ゲートウェイのメトリクス", h=
"""<p>CloudWatch（AWS/NATGateway）で状態確認。</p>"""
+tbl([["メトリクス","意味・対処"],
["**ErrorPortAllocation**","送信元ポート割当失敗（同一宛先への大量接続）→ NAT GWの分割/IP追加"],
["**IdleTimeoutCount**","アイドルタイムアウトで切れた接続数"],
["PacketsDropCount","ドロップ（NAT GW障害の兆候）"],
["ActiveConnectionCount / ConnectionAttemptCount","接続数"],
["BytesOutToDestination 等","転送量"]])
+"""<ul><li>アイドルタイムアウト：TCP <b class="key">350秒</b>、UDP 120秒。切断後はRSTが返る → インスタンス側で<b class="key">TCPキープアライブ</b>（350秒未満）</li>
<li>同一宛先(IP/ポート/プロトコル)への同時接続は<b class="key">1つのNAT IPあたり約55,000</b>が上限。UDP含め超えるとポート枯渇</li>
<li>対策：セカンダリEIPの追加、宛先分散、NAT GWをサブネット単位に分割</li></ul>""",
ox=[("NAT GWで約6分無通信後に接続が切れるのは、TCPアイドルタイムアウト（350秒）が原因として説明できる。",True,"350秒超でマッピングが消える。IdleTimeoutCountで確認しキープアライブで回避。"),
    ("ErrorPortAllocationが増える場合、NAT GWが送信元ポートを割り当てられていない。",True,"同一宛先への大量接続でポートが枯渇している。")]))
L[1].append(dict(t="Direct Connect・VPN のメトリクス", h=
"""<h5>Direct Connect（CloudWatch）</h5>"""
+tbl([["粒度","主なメトリクス"],
["接続","ConnectionState、ConnectionBpsEgress/Ingress、ConnectionLightLevelTx/Rx、ConnectionErrorCount"],
["**VIF**","VirtualInterfaceBpsEgress/Ingress、VirtualInterfacePpsEgress/Ingress"],
["LAG","LAG単位の状態/アクティブ接続数"]])
+"""<ul><li>どの事業部(BU)が帯域を使っているか → <b class="key">VIFごとのメトリクス</b>で比較して特定</li></ul>
<h5>Site-to-Site VPN</h5>
<ul><li><b class="key">TunnelState</b>（0=DOWN/1=UP）、TunnelDataIn/Out</li>
<li>トンネルのIKE/DPDログを<b class="key">CloudWatch Logsへ出力</b>可能</li>
<li>ルート有無の監視は別途（Lambdaでルートテーブル確認＋CloudWatchでトンネル状態）</li></ul>""",
ox=[("DXの帯域を使っているBUを特定するには、VIFごとのCloudWatchメトリクスを比較する。",True,"VIF単位でBps/Ppsが取れるため、VIFをBUごとに分けていれば特定できる。")]))
L[1].append(dict(t="AWS Config と EventBridge", h=
"""<p>Configは<b>設定の記録・準拠評価・変更履歴</b>。リアルタイム遮断ではなく<b>検知→修復</b>。</p>"""
+tbl([["要素","内容"],
["マネージドルール","vpc-flow-logs-enabled、**internet-gateway-authorized-vpc-only** 等"],
["カスタムルール","Lambda / CloudFormation Guard"],
["自動修復","**Systems Manager Automation**ランブックを実行"],
["組織展開","Organizationsで**全アカウントへルール配布**・コンフォーマンスパック"]])
+"""<ul><li>新規VPCにフローログを強制 → 組織ルール＋自動修復（S3宛フローログ作成）</li>
<li>IGW向けデフォルトルート追加の通知 → Configルール → <b class="key">EventBridge → SNS</b></li>
<li>SG変更でダウンタイム再発防止 → Config＋Automationで自動修復（GuardDutyは設定不一致検知に不向き）</li>
<li>NAT GW作成を検知して削除 → Configカスタムルール＋SSM Automation（準拠履歴も残る）</li></ul>""",
ox=[("GuardDutyは、セキュリティグループ設定が基準から外れたことの検出に最適である。",False,"設定準拠はAWS Config。GuardDutyは脅威検知。")]))
diag_cfg = """@startuml
!include <awslib/AWSCommon>
!include <awslib/Compute/all.puml>
!include <awslib/ApplicationIntegration/SNS.puml>
!include <awslib/ManagementAndGovernance/all.puml>
rectangle "各アカウント" as acc
CloudWatch(cw, "EventBridge /\\nCloudWatch", " ")
Lambda(fn, "Lambda\\n(Reachability Analyzer実行)", " ")
SNS(sns, "SNS 通知", " ")
acc -right-> cw : SG/NACL/ルート変更\\n(CloudTrail経由)
cw -right-> fn
fn -right-> sns : 失敗時
@enduml"""
L[1].append(dict(t="検知・通知・自動化パターン", h=
"""<h5>パターン集</h5>"""
+tbl([["要件","構成"],
["API操作を契機に処理","**CloudTrail → EventBridge** → Lambda/SNS"],
["設定逸脱の修復","**Config ルール → Automation**"],
["TGWドロップの遮断","TGWフローログ → Logs → Lambda → NACL更新＋SNS"],
["経路変更/BGP通知","Network Manager → EventBridge → SNS"],
["インターネット健全性","**CloudWatch Internet Monitor**（EventBridgeへ配信、API宛先で外部ツール連携）"]])
+"""<ul><li>CloudTrailはAPI履歴。通信そのものは見えない</li>
<li>EventBridgeは<b class="key">イベント駆動</b>、CloudWatchアラームは<b class="key">メトリクス閾値</b>が起点</li></ul>""",
d=diag_cfg,
ox=[("CloudTrailのイベントをEventBridgeのルールで捕捉し、Lambdaを起動できる。",True,"SG変更等のAPI操作を契機に自動処理を起動する定番構成。")]))

# ---------- L05 ハイブリッド/性能 ----------
L = ("ハイブリッド接続のトラブルシュート", [])
LESSONS.append(L)
L[1].append(dict(t="Direct Connect VIFダウンの切り分け", h=
"""<p>下位レイヤーから順に確認。</p>"""
+tbl([["層","確認点"],
["L1","物理接続UP、ライトレベル、ポート/光"],
["L2","**VLANタグ**一致、**ARPテーブル**にAWS側MAC"],
["L3","サブインターフェースの**IP/マスク**、Peer IPにping"],
["BGP","**TCP 179**の疎通、ASN、**MD5キー**、アドバタイズ範囲"]])
+"""<ul><li>物理UP＋ARPも見えるのにVIFがDOWN → <b class="key">TCP 179がブロック</b>（顧客ルーターのACL/FW）が原因</li>
<li>Peer IPにpingできない → サブIF IP/マスク・VLAN・ARPを確認</li>
<li>冗長はBFDで高速検出</li></ul>""",
ox=[("物理接続がUPでARPも解決できているのにプライベートVIFがDOWNなら、BGP（TCP 179）の疎通を疑う。",True,"L2まで正常ならBGPセッション確立の阻害（TCP 179・認証・ASN）を確認する。")]))
L[1].append(dict(t="VPN・MTU・性能のトラブル", h=
"""<h5>Site-to-Site VPN</h5>
<ul><li>トンネル不成立 → <b class="key">カスタマーゲートウェイ側のログ</b>でIKE/IPsecの不一致を確認</li>
<li>VPNトンネルオプションで、CGWが対応する<b class="key">フェーズ1/2パラメータに限定</b>して合わせる</li></ul>
<h5>MTU・大容量転送の失敗</h5>
<ul><li>ジャンボフレーム(9001)は<b class="key">VPC内・同一リージョンのピアリング等</b>で有効。<b class="key">VPN/インターネット</b>経由は1500以下</li>
<li>経路途中でMTUが小さい → PMTUD用の<b>ICMP Type3 Code4</b>をSG/NACLで許可、またはMSSクランプ</li></ul>
<h5>アプライアンス性能</h5>
<ul><li>拡張ネットワーキング(ENA)対応タイプ＋<b>インスタンスサイズ拡大</b>でスループット向上</li></ul>""",
ox=[("VPN経由の通信にもジャンボフレーム(9001)をそのまま使える。",False,"VPNは1500バイト前後。ジャンボフレームは経路全体で対応していないと失敗する。")]))

CT = [
ct("次の問いに答えなさい。（1つ選択）",
"VPC内EC2から発信したTCP通信について、送信元/宛先IP・ポートに加え、パケットのペイロード先頭8バイトまで収集・分析したい。最も適切なのはどれか。",
["VPCフローログをカスタム形式で作成し、payloadフィールドを追加する","EC2のENIをソースとしてTraffic Mirroringを設定し、パケット長を制限してターゲットへ送って分析する","Route 53 Resolverクエリログを有効にする","CloudTrailのデータイベントを有効にする"],
2,"フローログはメタデータのみでペイロードは取得できない。Traffic MirroringでENIのパケットをコピーし、ペイロード先頭のみを取り出して分析する。ResolverクエリログはDNS、CloudTrailはAPI履歴。",
"VPCフローログ／フローログの基本\nTraffic Mirroring の仕組み"),
ct("次の問いに答えなさい。（1つ選択）",
"Traffic Mirroringのターゲットとしてミラー先にNLBを使ったが、分析ツールにトラフィックが届かない。原因として最も可能性が高いのはどれか。",
["NLBにTCP 80のリスナーしかなく、UDPリスナーがない","NLBがインターネット向けではない","ミラー元ENIにElastic IPがない","ミラー先のNLBにスティッキーセッションがない"],
1,"ミラーパケットはVXLAN（UDP 4789）で送られるため、NLBにはUDPリスナーが必要。EIPやスティッキーセッションは無関係。",
"Traffic Mirroring の仕組み\nTraffic Mirroring の設計・トラブル"),
ct("次の問いに答えなさい。（1つ選択）",
"EC2の約6分間の無通信後にNAT GW経由の接続が切断される。原因と対処の組合せとして正しいものはどれか。",
["NAT GWのTCPアイドルタイムアウト(350秒)が原因。IdleTimeoutCountを確認し、インスタンス側でTCPキープアライブを設定する","NACLのエフェメラルポート不足が原因。NACLを緩和する","NAT GWのEIPが不足している。EIPを追加する","ルートテーブルが未関連付け。関連付けを行う"],
1,"NAT GWのTCPアイドルタイムアウトは350秒。超過するとマッピングが消えるため、キープアライブで維持する。EIPやNACLが原因なら最初から通信できない。",
"NAT ゲートウェイのメトリクス"),
ct("次の問いに答えなさい。（1つ選択）",
"DirectConnectの物理接続はUPでARPテーブルにもAWS側MACが見えているが、プライベートVIFだけがDOWNのままである。最初に確認すべきものはどれか。",
["光ファイバーのライトレベル","顧客ルーターでBGP（TCP 179）がブロックされていないか","VPCルートテーブルのデフォルトルート","VGWのASN変更"],
2,"L1/L2が正常ならBGPセッション確立の阻害（TCP 179・MD5・ASN）が疑わしい。ルートテーブルはBGP確立後の話。",
"Direct Connect VIFダウンの切り分け"),
ct("次の問いに答えなさい。（2つ選択）",
"TGW経由で新VPCのWindowsサーバーからドメインコントローラへ接続できない。原因調査に適した方法を2つ選べ。",
["Network Managerのルートアナライザーで経路（ルート）を確認する","GuardDutyの検出結果を確認する","VPCフローログでREJECTを確認しSG/NACLの拒否を特定する","Route 53 Resolverクエリログを無効にする","CloudTrailでTGWの料金を確認する"],
[1,3],"ルートアナライザーでTGWを含む経路を確認し、フローログでREJECT有無からSG/NACLを確認する。GuardDutyは脅威検知で疎通調査には不向き。",
"Network Manager とルート分析\nVPCフローログ／分析方法とコスト設計",multi=2),
ct("次の問いに答えなさい。（1つ選択）",
"ALB配下アプリについて、クライアントIP・URLパス・レスポンスコード・処理遅延を分析したい。最も運用効率が良い方法はどれか。",
["VPCフローログをCloudWatch Logsへ出力する","ALBアクセスログをS3へ出力し、Athenaでクエリする","Traffic MirroringでALBのENIをミラーする","Route 53 Resolverクエリログを有効にする"],
2,"L7情報はALBアクセスログ（S3出力）にあり、Athenaで分析する。フローログにはパスやステータスは含まれない。",
"ELBアクセスログ"),
ct("次の問いに答えなさい。（1つ選択）",
"全アカウントで、新規VPCにフローログを必ず有効化し、特定のS3バケットへ送りたい。運用負荷が最小の方法はどれか。",
["各アカウントの管理者にCLI手順書を配布する","Organizationsにconfigルール（vpc-flow-logs-enabled）を展開し、Systems Manager Automationによる自動修復でフローログを作成する","GuardDutyを全アカウントで有効にする","Trusted Advisorの週次レポートで確認する"],
2,"Config組織ルールと自動修復で検出と是正を自動化できる。GuardDutyは設定強制には使えない。",
"AWS Config と EventBridge"),
ct("次の問いに答えなさい。（1つ選択）",
"SGが変更されるたびに「インターネット→EC2のTCP 443」の到達性を自動検証し、不通なら通知したい。構成として最も適切なものはどれか。",
["SG変更を検知するEventBridgeルールからLambdaを起動してReachability Analyzerを実行し、失敗時にSNSで通知する","毎日手動でtelnet確認する","フローログのREJECT数をCloudWatchダッシュボードで毎日見る","TGWフローログを有効にする"],
1,"EventBridge→Lambda→Reachability Analyzer→SNSで変更契機の自動検証ができる。ダッシュボードの手動確認は自動化に当たらない。",
"VPC Reachability Analyzer\n検知・通知・自動化パターン"),
ct("次の問いに答えなさい。（2つ選択）",
"NATゲートウェイ経由の通信量が急増した原因を調べたい。適切な方法を2つ選べ。",
["NAT GWのENIでフローログを有効化し、CloudWatch Logs Insightsで集計する","NAT GWのENIでフローログをS3へ出力し、Athenaで集計する","EC2のインスタンスストアを確認する","Route 53のDNSQueriesメトリクスで調べる","Traffic Mirroringの設定を削除する"],
[1,2],"NAT GWのENIのフローログ（pkt-srcaddr等で元のIPを確認）を、Logs InsightsまたはS3＋Athenaで分析する。",
"フローログの基本\nレコード形式とカスタムフィールド\n分析方法とコスト設計",multi=2),
ct("次の問いに答えなさい。（1つ選択）",
"EC2/RDSの全通信ログを12か月保存し、90日以降は低頻度アクセスとしたい。さらにvpc-id、subnet-id、tcp-flagsも記録したい。最も低コストな方法はどれか。",
["デフォルト形式のフローログをCloudWatch Logsへ出力する","カスタム形式のフローログをS3へ出力し、S3ライフサイクルで90日後にS3 Standard-IAへ移行する","フローログをData Firehose経由でOpenSearchに保存する","Traffic Mirroringで12か月分保存する"],
2,"追加フィールドはカスタム形式で指定でき、長期保管はS3＋ライフサイクルが最安。CloudWatch LogsやOpenSearchは長期保存コストが高い。",
"レコード形式とカスタムフィールド\n分析方法とコスト設計"),
]
