from helpers import *

TITLE = "IPv6・その他（NAT/EIP/DHCP/MTU/IPAM等）"
LESSONS = []

# ---------- L01 IPv6 ----------
L = ("IPv6", [])
LESSONS.append(L)
L[1].append(dict(t="VPCのIPv6基礎", h=
"""<p>IPv6はVPCに追加する形（IPv4は無効化不可）で、<b>デュアルスタック</b>が基本。</p>"""
+tbl([["項目","内容"],
["VPC CIDR","Amazon提供 **/56**（またはBYOIP/IPAM）"],
["サブネット","**/64**"],
["アドレス性質","**すべてグローバル（パブリック）**。NAT不要"],
["インターネット向け","IGW（双方向）／**Egress-only IGW**（発信のみ）"],
["ルート","IPv6宛 **::/0** を IGW または EIGW へ"],
["SG/NACL","**IPv6用のルールを別途**追加（IPv4ルールは適用されない）"]])
+"""<ul><li>プライベートサブネットで<b class="key">発信のみ許可・着信不可</b> → Egress-only IGW作成＋::/0ルート</li>
<li>EIGWは<b class="key">IPv6専用・ステートフル</b>。IPv4にはNAT GW</li></ul>""",
ox=[("Egress-only インターネットゲートウェイは、IPv6の発信のみを許可し、インターネットからの着信を遮断する。",True,"IPv6用のステートフルな出口専用ゲートウェイ。IPv4にはNAT GWを使う。"),
    ("IPv6アドレスのEC2からのアウトバウンドにもNATゲートウェイが必須である。",False,"IPv6はグローバルアドレスのためNAT不要。出口専用にしたい場合はEIGWを使う。")]))
L[1].append(dict(t="デュアルスタックとIPv6専用サブネット", h=
"""<h5>デュアルスタック化の手順</h5>
<ul><li>① VPCにIPv6 CIDRを関連付け → ② サブネットに/64を割当 → ③ ENIにIPv6割当 → ④ ルートテーブルに ::/0 → ⑤ SG/NACLにIPv6ルール</li>
<li>IPv4が枯渇した環境 → <b class="key">セカンダリIPv4を持つサブネット</b>を作りIPv6 CIDRを関連付けてASG等を移行</li></ul>
<h5>IPv6専用サブネット</h5>
<ul><li>Nitroインスタンスで利用可。IPv4アドレスなし</li>
<li>IPv4のみのサービスへは <b class="key">DNS64</b>（サブネットで有効化）＋<b class="key">NAT64</b>（NAT GW）</li>
<li>ルート：<b class="key">64:ff9b::/96 → NAT GW</b></li></ul>
<h5>NLBのデュアルスタック</h5>
<ul><li>IPv6が届かない場合：サブネットのIPv6 CIDR・ターゲット側のIPv6アドレス・<b class="key">ルートテーブルのIPv6ルート</b>・SG/NACLを確認</li></ul>""",
ox=[("IPv6専用EC2がIPv4のみのサービスと通信するには、サブネットでDNS64を有効にし、64:ff9b::/96をNAT GWへ向ける。",True,"DNS64でIPv6アドレスを合成し、NAT64（NAT GW）でIPv4へ変換する。")]))
diag_hyb = """@startuml
!include <awslib/AWSCommon>
!include <awslib/Compute/all.puml>
!include <awslib/NetworkingAndContentDelivery/all.puml>
rectangle "オンプレミス" { VPCCustomerGateway(cgw, "ルーター", " ") }
TransitGateway(tgw, "Transit Gateway", " ")
rectangle "VPC (デュアルスタック)" {
  EC2(ec2, "EC2", " ")
  VPCInternetGateway(eigw, "Egress-only IGW", " ")
}
cgw -right-> tgw : Transit VIF(IPv4/IPv6 BGPピア)\\nまたはVPN(IPv6対応)
tgw -right-> ec2
ec2 -down-> eigw : IPv6発信のみ
@enduml"""
L[1].append(dict(t="ハイブリッド接続のIPv6対応", h=
"""<p>接続方式ごとのIPv6対応。</p>"""
+tbl([["接続","IPv6"],
["Direct Connect VIF","VIFごとに**IPv4とIPv6のBGPピア**を持てる（プライベート/パブリック/トランジット）"],
["Site-to-Site VPN（**TGW/DXGW**）","IPv6対応（内側IPv6）。**IP版は既存接続で変更不可**→新規作成"],
["Site-to-Site VPN（**VGW**）","**VPN経由のIPv6は非対応**"],
["VPCピアリング","IPv6対応"],
["TGWピアリング","対応"]])
+"""<ul><li>VGW+VPNのVPCをIPv6対応にしたい → 各リージョンに<b class="key">TGW</b>＋TGWピアリング、IPv4/IPv6対応VPNを<b class="key">TGWへ新規作成</b></li>
<li>DX+バックアップVPNをデュアルスタック化 → 新VPN作成後に旧VPN削除、VIFにIPv6を追加（またはデュアルスタックの新VIF）</li>
<li>冗長DX 2本 → 各接続にVIFを構成し、IPv4/IPv6両アドレスファミリをカバー</li>
<li>TGW構成のまま発信専用IPv6 → トランジットVIFにIPv6 BGPピア追加＋VPN IPv6化＋EIGW追加</li></ul>""",
d=diag_hyb,
ox=[("既存のSite-to-Site VPN接続のトンネルIPバージョンを後からIPv6に変更できる。",False,"変更不可。IPv6対応の新規VPN接続を作成する。"),
    ("VGWに終端するSite-to-Site VPNでは、IPv6トラフィックをトンネル内で通せない。",True,"IPv6対応VPNはTGW等に終端する。")]))

# ---------- L02 NAT/EIP/DHCP ----------
L = ("NAT・EIP・DHCP・DNS", [])
LESSONS.append(L)
L[1].append(dict(t="NAT ゲートウェイ", h=
"""<p>プライベートサブネットからのIPv4発信を許可し、着信接続は受けない。</p>"""
+tbl([["項目","NAT Gateway","NATインスタンス"],
["管理","マネージド・冗長はAZ内","自己管理（SG・パッチ）"],
["帯域","自動スケール（最大100Gbps）","インスタンスサイズ依存"],
["ソース/宛先チェック","不要","**無効化が必須**"],
["EIP","パブリックNATは**EIP必須**","EIPまたはパブリックIP"],
["ポートフォワード/SG","SG不可（NACLは可）","可"]])
+"""<ul><li><b class="key">AZ単位</b>の配置。AZ障害対策は各AZに作成し、同一AZのルートテーブルへ</li>
<li>プライベートNAT GW：重複CIDRへのNAT・オンプレ/他VPC向けIP変換（IGW不要）</li>
<li>コスト：S3/DynamoDBは<b class="key">ゲートウェイエンドポイント</b>でNAT経由を回避</li>
<li>ポート枯渇・アイドル切断の対処は第6章のメトリクスを参照</li></ul>""",
ox=[("NATゲートウェイは1つ作れば全AZのサブネットから障害時も自動的に使われる。",False,"NAT GWはAZ内で冗長化されるがAZ単位のリソース。AZ障害耐性は各AZに作成して実現する。")]))
L[1].append(dict(t="Elastic IPとBYOIP", h=
"""<p>EIP＝アカウントに割り当てる固定のパブリックIPv4。</p>"""
+tbl([["項目","内容"],
["割り当て","インスタンス/ENIに**関連付け・再関連付け**（別インスタンスへ移せる）"],
["課金","**すべてのパブリックIPv4が時間課金**（使用/未使用を問わず）"],
["クォータ","リージョンごとの上限あり（緩和申請可）"],
["BYOIP","自社保有のIPレンジをAWSに持ち込み、そこからEIPを払い出し"],
["IPAM","パブリックIPプールでBYOIPを管理"]])
+"""<ul><li>ASGでネットワークアプライアンスをHA運用＋BYOIPのEIPを公開用に使う → 起動時に<b class="key">cloud-init（ユーザーデータ）</b>でセカンダリENIを接続し、EIPを関連付ける（障害時は別インスタンスへ付け替え）</li>
<li>EIPはリージョン内の単位。リージョンを跨ぐ固定IPは<b>Global Accelerator</b>（アニーキャストIP）</li></ul>""",
ox=[("EIPは、インスタンス障害時に別のインスタンスへ関連付け直して同じパブリックIPを引き継げる。",True,"EIPは再関連付け可能で、HA構成の公開IP固定に使われる。")]))
L[1].append(dict(t="DHCPオプションセットとDNS", h=
"""<h5>DHCPオプションセット</h5>"""
+tbl([["項目","内容"],
["設定項目","domain-name-servers / domain-name / ntp-servers / netbios-name-servers / netbios-node-type"],
["適用","VPCに**1つ**関連付け"],
["変更","作成後に**編集不可**。新規作成→VPCに関連付け替え（リース更新で反映）"],
["既定","AmazonProvidedDNS（VPCのCIDR+2のアドレス）"]])
+"""<h5>VPCのDNS属性</h5>
<ul><li><b class="key">enableDnsSupport</b>：Amazon DNS（リゾルバ）を有効化</li>
<li><b class="key">enableDnsHostnames</b>：パブリックIP付きインスタンスにDNS名付与。プライベートDNS（エンドポイント/PHZ）の前提</li>
<li>ハイブリッドDNSは<b class="key">Route 53 Resolver</b>のインバウンド/アウトバウンドエンドポイント＋転送ルール。独自DNSを指定する場合はDHCPオプションセットでDNSサーバーを設定</li></ul>""",
ox=[("既存のDHCPオプションセットの値は、後から編集できる。",False,"編集不可。新しいセットを作成してVPCに関連付ける。")]))

# ---------- L03 MTU/性能 ----------
L = ("MTUと性能", [])
LESSONS.append(L)
L[1].append(dict(t="MTUの全体像", h=
"""<p>経路上の<b>最小MTU</b>が実効値。大きいフレームは経路全体が対応しないと失敗する。</p>"""
+tbl([["経路","MTU"],
["VPC内・同一リージョンのピアリング","**9001**（ジャンボ）"],
["リージョン間ピアリング","1500"],
["Transit Gateway（VPC/DX/ピアリングアタッチメント）","**8500**"],
["Site-to-Site VPN","1500未満（ESP分のオーバーヘッドあり）"],
["インターネット/IGW宛","1500"],
["Direct Connect プライベートVIF","9001（既定1500、変更可）"],
["Direct Connect トランジットVIF","8500"],
["Direct Connect パブリックVIF","1500"]])
+"""<ul><li><b class="key">パスMTUディスカバリ（PMTUD）</b>：ICMP「Fragmentation Needed（Type3/Code4）」をSG/NACLで許可。IPv6ではルーターが断片化しないため特に重要</li>
<li>VPN/インターネット経由で大容量転送が一部失敗 → ジャンボ前提が原因。<b class="key">MSSクランプ</b>/MTU 1500統一で対処</li>
<li>クラスタープレイスメントグループ内はジャンボで効率UP</li></ul>""",
ox=[("Transit Gatewayを経由する通信のMTUは8500である。",True,"VPC/DX/ピアリングアタッチメント経由は8500。VPN接続は1500未満。"),
    ("インターネット経由の通信でもジャンボフレーム(9001)を使える。",False,"IGW/インターネットは1500。大きなフレームはPMTUDに失敗する。")]))
L[1].append(dict(t="拡張ネットワーキングとEFA", h=
"""<p>インスタンスのネットワーク性能の要素。</p>"""
+tbl([["要素","内容"],
["**拡張ネットワーキング**","ENA（最大100Gbps級）。低遅延・高PPS・低ジッタ"],
["インスタンスサイズ","**サイズが大きいほど帯域/PPSが増える**"],
["**EFA**","OSバイパスでHPC/MLの低遅延通信（MPI/NCCL）。ENAの機能を含む"],
["ENA Express","単一フロー帯域を拡大（同一AZ内）"],
["単一フロー上限","配置グループ外 5Gbps／クラスタープレイスメントグループ内 10Gbps"],
["診断","ethtoolの *_allowance_exceeded 統計（bw/pps/conntrack）"]])
+"""<ul><li>VPCからオンプレ向け全通信がセキュリティアプライアンスを通る構成で性能を上げる → <b class="key">拡張ネットワーキング対応タイプ＋インスタンスサイズ拡大</b></li>
<li>HPC：<b class="key">クラスタープレイスメントグループ</b>の同一サブネットにEFA対応インスタンス</li></ul>""",
ox=[("HPCの低遅延通信には、クラスタープレイスメントグループ内にEFA対応インスタンスを配置するのが適する。",True,"同一AZに近接配置し、EFAでOSバイパス通信を行う。")]))
L[1].append(dict(t="プレイスメントグループ", h=
"""<p>インスタンスの物理配置を制御。</p>"""
+tbl([["種類","特徴","用途"],
["**クラスター**","同一AZ内の近接配置。低遅延・高スループット","HPC・密結合"],
["**パーティション**","ラックを分離したパーティション","Hadoop/Cassandra等"],
["**スペ​レッド**","別ラックに最大7台/AZ","重要な少数インスタンス"]]).replace("スペ​レッド","スプレッド")
+"""<ul><li>クラスターは<b class="key">単一AZ</b>。キャパシティ不足を避けるため同種インスタンスで一括起動が推奨</li>
<li>ネットワーク性能向上が目的ならクラスター、障害分離が目的ならスプレッド/パーティション</li></ul>""",
ox=[]))

# ---------- L04 その他 ----------
L = ("IaC・マルチキャスト・ハイブリッドストレージ", [])
LESSONS.append(L)
L[1].append(dict(t="CloudFormation / CDK", h=
"""<h5>VGW + VPN + ルートでロールバックする</h5>
<ul><li>VPCへのVGWアタッチ（<b class="key">VPCGatewayAttachment</b>）完了前にルート/ルート伝播を作ると失敗</li>
<li>対策：ルート/<b class="key">VPNGatewayRoutePropagation</b>側に<b class="key">DependsOn</b>でアタッチメントを指定</li>
<li>IGWも同様（ルートはIGWアタッチ後）</li></ul>
<h5>CDK</h5>"""
+tbl([["課題","方法"],
["環境差分（アカウント/リージョン）","スタックの<b>env</b>、**コンテキスト**・環境変数で吸収"],
["多環境への自動配備","共有アカウントの**CDK Pipelines**から各環境へ（クロスアカウントはbootstrap要）"],
["クロスアカウントのピアリング","PeerRoleArn＋ルートリソース（第7章）"]])
+"""<ul><li>共有部品は手作業にせず、コードで再現可能に管理</li></ul>""",
ox=[("CloudFormationでVGWアタッチ前にルートを作って失敗する場合、ルート側にDependsOnを追加する。",True,"依存関係を明示し、アタッチ完了後に作成させる。")]))
L[1].append(dict(t="Transit Gatewayマルチキャスト", h=
"""<p>TGWは<b>マルチキャスト</b>（1対多）に対応。株式配信などに利用。</p>"""
+tbl([["設定要素","内容"],
["TGW","作成時にマルチキャストサポートを**有効化**"],
["マルチキャストドメイン","**VPCアタッチメントを関連付け**、対象サブネットを関連付け"],
["グループメンバー/ソース","**IGMPv2**（動的）または**静的**登録（受信ENI）"],
["SG","ソース/メンバーの**UDPトラフィック**を許可"],
["インスタンス","Nitroが前提"]])
+"""<ul><li>別VPCの受信側へ届ける → 受信ENIをグループに登録、ドメインへアタッチメント/サブネットを関連付け、SGでUDP許可</li>
<li>マルチキャストはUDPベース（TCP不可）</li></ul>""",
ox=[("TGWマルチキャストの受信側を登録するには、ドメインにアタッチメントを関連付け、受信ENIをグループに登録する。",True,"IGMPまたは静的でメンバー登録し、SGでUDPを許可する。")]))
L[1].append(dict(t="Storage Gatewayのネットワーク", h=
"""<p>オンプレとAWSストレージを橋渡しするハイブリッドストレージ。</p>"""
+tbl([["項目","内容"],
["タイプ","S3ファイル / FSxファイル / **テープ** / ボリューム"],
["接続","**インターネット**、**DX（パブリックVIF）**、**VPCエンドポイント（PrivateLink）**"],
["ゲートウェイ形態","仮想アプライアンス / ハードウェア / EC2"]])
+"""<ul><li>テープバックアップ置き換えの<b class="key">初期テスト</b>は既存のインターネット接続で十分。専用線不要で最小コスト</li>
<li>閉域化したい場合は<b class="key">VPCエンドポイント</b>経由（DX/VPN上）</li></ul>""",
ox=[("Storage Gatewayの導入には必ずDirect Connectが必要である。",False,"インターネット経由でも利用可。閉域にしたい場合にDXやVPCエンドポイントを使う。")]))

CT = [
ct("次の問いに答えなさい。（1つ選択）",
"プライベートサブネットのインスタンスにIPv6でインターネットへ発信させたいが、着信は許可したくない。正しい構成はどれか。",
["NATゲートウェイを作成し ::/0 を向ける","Egress-only インターネットゲートウェイを作成し ::/0 をそのEIGWへ向ける","IGWを作成しIPv6のルートを追加し、SGで着信を許可しない","VGWを作成する"],
2,"EIGWはIPv6用の発信専用ゲートウェイ。NAT GWはIPv4用でIPv6のデフォルトルート先にはならない。",
"VPCのIPv6基礎"),
ct("次の問いに答えなさい。（1つ選択）",
"IPv6専用サブネットのEC2から、IPv4のみ対応のサービスと通信したい。正しい設定はどれか。",
["サブネットでDNS64を有効化し、64:ff9b::/96をNAT Gatewayへ向けるルートを追加する","Egress-only IGWに64:ff9b::/96のルートを追加する","VPCピアリングを追加する","DHCPオプションセットを変更する"],
1,"DNS64でIPv6アドレスを合成し、NAT64(NAT GW)でIPv4宛に変換する。",
"デュアルスタックとIPv6専用サブネット"),
ct("次の問いに答えなさい。（1つ選択）",
"VGW経由のSite-to-Site VPNで接続している既存VPCと、別リージョンの新VPCをつなぎ、オンプレとのIPv6通信もサポートしたい。最も適切な構成はどれか。",
["VGW同士をピアリングする","各リージョンにTGWを置いてTGWピアリングし、IPv4/IPv6対応のVPNをTGWに作成する","既存VPN接続をIPv6に変更する","VPCピアリングのみ"],
2,"VGWはVPN経由のIPv6に非対応。TGWへIPv6対応VPNを新規作成する。既存VPNのIP版は変更できない。",
"ハイブリッド接続のIPv6対応"),
ct("次の問いに答えなさい。（1つ選択）",
"デュアルスタックNLB経由のIPv6通信がバックエンドEC2に届かない。確認すべき点として最も適切なものはどれか。",
["EC2サブネットのルートテーブルにIPv6のルートがあるか（SG/NACLのIPv6許可も含む）","NLBのアイドルタイムアウト","DHCPオプションセット","EIPの数"],
1,"IPv6はIPv4と別にルート・SG/NACLを設定する。IPv6関連の経路・ルール欠落が典型原因。",
"デュアルスタックとIPv6専用サブネット"),
ct("次の問いに答えなさい。（1つ選択）",
"大容量ファイル転送が、特定のクライアントからだけ失敗する。サーバーはクラスタープレイスメントグループでジャンボフレームを使用している。可能性が高い原因はどれか。",
["クライアントがVPN/インターネット経由で、経路のMTUが小さくジャンボが通らない","サーバーのEIPが不足","NATゲートウェイの帯域不足","DHCPのリース期限"],
1,"ジャンボ(9001)は経路全体が対応する場合のみ有効。VPN/インターネットは1500以下で、PMTUDが機能しないと失敗する。",
"MTUの全体像"),
ct("次の問いに答えなさい。（2つ選択）",
"VPCからオンプレ向けの全アウトバウンドがEC2上のセキュリティアプライアンスを通る。スループットを上げる方法を2つ選べ。",
["拡張ネットワーキング対応のインスタンスタイプを使う","インスタンスサイズを大きくする","アプライアンスを別のAZに移す","EIPを追加する","DHCPオプションセットを変更する"],
[1,2],"拡張ネットワーキング（ENA）と大きなインスタンスサイズで帯域・PPSが向上する。",
"拡張ネットワーキングとEFA",multi=2),
ct("次の問いに答えなさい。（1つ選択）",
"低レイテンシ・高スループットが求められるHPCワークロードに最適な構成はどれか。",
["スプレッドプレイスメントグループとt3インスタンス","クラスタープレイスメントグループの同一サブネットにEFA対応インスタンスを配置","複数AZに分散配置","NAT Gatewayを経由"],
2,"クラスタープレイスメントグループで近接配置し、EFAでOSバイパス通信を行う。",
"拡張ネットワーキングとEFA\nプレイスメントグループ"),
ct("次の問いに答えなさい。（1つ選択）",
"CloudFormationでVGW、VPN、ルートテーブルのルートを一括作成するとロールバックする。原因と対処はどれか。",
["ルート作成時にVGWのアタッチが未完了のため、ルート側にDependsOnでアタッチメントを指定する","VPNのCIDRが重複しているため","ルートテーブルの上限超過","SGが未作成"],
1,"ルート/伝播はVPCへのVGWアタッチ完了後でなければ作れない。DependsOnで順序を保証する。",
"CloudFormation / CDK"),
ct("次の問いに答えなさい。（1つ選択）",
"ASGでネットワークアプライアンスをHA運用しており、BYOIPのEIPを公開用に使っている。障害時に新インスタンスへ公開IPを引き継ぐ方法はどれか。",
["Route 53のTTLを短くする","ユーザーデータ（cloud-init）で2つ目のENIを接続し、EIPを関連付ける","新インスタンスのパブリックIPを手動で連絡","NAT Gatewayを追加"],
2,"EIPは再関連付け可能。起動時スクリプトで自動化することでHA構成が維持できる。",
"Elastic IPとBYOIP"),
ct("次の問いに答えなさい。（3つ選択）",
"TGWマルチキャストで株式データを別VPCの受信側へ届けたい。必要な設定を3つ選べ。",
["受信ENIをマルチキャストグループに登録する（IGMPまたは静的）","マルチキャストドメインにVPCアタッチメントを関連付ける","SGでUDPトラフィックを許可する","SGでTCP 443のみ許可する","VPCピアリングを追加する"],
[1,2,3],"マルチキャストはUDPで、メンバー登録・ドメイン関連付け・SG許可が必要。",
"Transit Gatewayマルチキャスト",multi=3),
]
