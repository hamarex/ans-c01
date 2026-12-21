from helpers import *

TITLE = "マルチアカウント・共有・PrivateLink・エンドポイント"
LESSONS = []

# ---------- L01 VPCピアリング ----------
L = ("VPCピアリング", [])
LESSONS.append(L)
diag_peer = """@startuml
!include <awslib/AWSCommon>
!include <awslib/Compute/all.puml>
!include <awslib/NetworkingAndContentDelivery/all.puml>
rectangle "VPC-A 10.0.0.0/16" { EC2(a, "EC2", " ") }
rectangle "VPC-B 10.1.0.0/16" { EC2(b, "EC2", " ") }
rectangle "VPC-C 10.2.0.0/16" { EC2(c, "EC2", " ") }
a <-right-> b : ピアリング
b <-right-> c : ピアリング
a .down.> c : 推移的ルーティング不可\\n(A-C直接ピアが必要)
@enduml"""
L[1].append(dict(t="VPCピアリングの基本と制約", h=
"""<p>2つのVPCをプライベートIPで接続する1対1の関係。</p>"""
+tbl([["項目","内容"],
["範囲","同一/別アカウント、同一/別リージョン"],
["CIDR","**重複不可**"],
["推移的ルーティング","**不可**（A-B、B-CでもA-C不可）"],
["エッジ間ルーティング","不可（相手VPCのIGW/NAT/VPN/DX経由は使えない）"],
["帯域","専用の**帯域制限なし**・単一障害点なし"],
["設定","両側のルートテーブルに相手CIDR→pcxを追加。承諾はアクセプタ側"]])
+"""<ul><li>3VPC間でノード間の高帯域を最大化 → <b class="key">ピアリングのフルメッシュ</b>（TGWの帯域上限を回避）</li>
<li>VPC数が増えるとメッシュ管理が破綻 → <b class="key">Transit Gateway</b></li></ul>""",
d=diag_peer,
ox=[("VPC-AとVPC-B、VPC-BとVPC-Cをピアリングすれば、VPC-AとVPC-Cも通信できる。",False,"ピアリングは<b class=\"key\">推移的ルーティング不可</b>。A-C間にも直接のピアリングが必要。"),
    ("CIDRが重複するVPC同士はピアリングできない。",True,"重複CIDRはピアリング不可。重複時の接続はPrivateLinkを使う。")]))
L[1].append(dict(t="ピアリングの運用・クロスアカウント", h=
"""<h5>設定のポイント</h5>
<ul><li>クロスアカウント：リクエスト側が作成→**アクセプタ側が承諾**→両側でルート追加</li>
<li>SGのルールで相手VPCのSGを参照可（同一リージョン）</li>
<li>DNS解決：双方で「ピアVPCからのDNS解決」を有効化するとプライベートDNS名がプライベートIPに解決</li>
<li>リージョン間ピアリングの通信は暗号化・AWSバックボーン経由</li></ul>
<h5>CloudFormationでクロスアカウント</h5>"""
+tbl([["リソース","ポイント"],
["AWS::EC2::VPCPeeringConnection","**PeerRoleArn**（相手アカウントのIAMロール。承諾権限を持つ）を指定"],
["AWS::EC2::Route","各VPCのルートテーブルに相手CIDRのルートを追加"]])
+"""<ul><li>共有サービスへのNLB＋ピアリング：別VPCのターゲットは<b class="key">IPで登録</b>。NLB有効AZとNACL双方向許可が必要</li>
<li>Ingress VPC→多数のサービスVPC：コスト最小は<b class="key">ピアリング＋NLBのゾーナルDNS名</b>（AZ内に閉じて転送料削減）</li></ul>""",
ox=[("CloudFormationでクロスアカウントのピアリングを作成するには、PeerRoleArnを指定する。",True,"相手アカウントのロールを引き受けて承諾できるようにする。ルートは別途リソースで追加。")]))

# ---------- L02 TGWマルチアカウント ----------
L = ("Transit Gatewayのアカウント間共有", [])
LESSONS.append(L)
diag_tgw = """@startuml
!include <awslib/AWSCommon>
!include <awslib/Compute/all.puml>
!include <awslib/NetworkingAndContentDelivery/all.puml>
rectangle "ネットワークアカウント" {
  TransitGateway(tgw, "Transit Gateway", " ")
}
rectangle "アカウントA" { EC2(a, "VPC-A", " ") }
rectangle "アカウントB" { EC2(b, "VPC-B", " ") }
tgw -[#blue]-> a : RAM共有→アタッチ要求\\n→承認
tgw -[#blue]-> b
@enduml"""
L[1].append(dict(t="TGWをRAMで共有する流れ", h=
"""<p>別アカウントのVPCを1つのTGWへ接続する手順。</p>"""
+tbl([["手順","担当"],
["① TGWを**AWS RAMで共有**（組織単位 or アカウント単位）","TGW所有側"],
["② 共有を受諾（Organizations内で共有有効なら自動）","利用側"],
["③ 利用側がVPCアタッチメントを作成","利用側"],
["④ アタッチメントを**承認**（自動承認設定でも可）","TGW所有側"],
["⑤ VPC・TGWのルートテーブルを設定","双方"]])
+"""<ul><li>TGWを複数チームが別々に持っている → 1つを<b class="key">RAMで共有</b>し、他チームのVPCをアタッチさせて統合</li>
<li>新規/既存アカウントの自動接続 → アカウント作成イベント（Control Tower）をEventBridge/Lambdaで検知しCloudFormationでアタッチメントを展開</li></ul>""",
d=diag_tgw,
ox=[("別アカウントのVPCをTGWに接続するには、TGWをRAMで共有した後、利用側がアタッチメントを作成する。",True,"共有後、利用側が作成し、所有側で承認する流れ（自動承認設定も可）。")]))
L[1].append(dict(t="TGWアタッチメントとAZの注意点", h=
"""<h5>AZとサブネット</h5>
<ul><li>TGWアタッチメントは<b class="key">指定したAZのサブネット</b>にENIを置く</li>
<li>VPCに新AZのサブネットを追加しても、<b class="key">アタッチメントにそのサブネットを追加しない限り</b>そのAZの通信はTGWへ届かない</li>
<li>アカウント間でAZ名がずれる → <b>AZ ID（use1-az1等）</b>で突合</li></ul>
<h5>その他</h5>"""
+tbl([["機能","ポイント"],
["**アプライアンスモード**","検査VPCのアタッチメントで有効化。往復の通信を同一AZのアプライアンスに固定（対称ルーティング）"],
["ルートテーブル","関連付け（Association）と伝播（Propagation）でセグメント分離"],
["共有DXGW","複数リージョンのTGWを同一DXGW＋トランジットVIFで接続"]])
+"""<ul><li>同一アカウント内でもAZの追加時は<b class="trap">ひっかけ</b>：サブネットを作っただけではダメ</li></ul>""",
ox=[("共有TGWに接続済みのVPCへ新AZのサブネットを追加すれば、自動的にそのAZからTGWへ通信できる。",False,"アタッチメントに新サブネットを明示的に追加する必要がある。")]))

# ---------- L03 PrivateLink ----------
L = ("AWS PrivateLink", [])
LESSONS.append(L)
diag_pl = """@startuml
!include <awslib/AWSCommon>
!include <awslib/Compute/all.puml>
!include <awslib/NetworkingAndContentDelivery/all.puml>
rectangle "コンシューマVPC 10.0.0.0/16" {
  EC2(client, "クライアント", " ")
  VPCEndpoints(ep, "インターフェイス\\nエンドポイント(ENI)", " ")
}
rectangle "プロバイダVPC 10.0.0.0/16 (重複OK)" {
  ELBNetworkLoadBalancer(nlb, "NLB", " ")
  EC2(svc, "サービス", " ")
}
client -right-> ep
ep -right-> nlb : PrivateLink\\n(エンドポイントサービス)
nlb -right-> svc
@enduml"""
L[1].append(dict(t="PrivateLinkの構成要素", h=
"""<p>VPC間・SaaS・AWSサービスへ<b>片方向</b>・プライベートに接続する仕組み。</p>"""
+tbl([["役割","構成"],
["プロバイダ","サービスを**NLB（またはGWLB）**の背後に置き、**エンドポイントサービス**として公開"],
["コンシューマ","自VPCに**インターフェイスエンドポイント**（ENI）を作成"],
["承認","プロバイダが接続を承認（受諾必須設定／許可プリンシパル）"],
["DNS","エンドポイント固有DNS名。プロバイダ独自ドメインのプライベートDNS名も可"]])
+"""<ul><li><b class="key">CIDR重複でも接続可</b>（ピアリング/TGWは不可）。IGW/VPN/NAT不要</li>
<li>通信は<b class="key">コンシューマ→プロバイダの一方向</b>のみ。プロバイダ側から開始はできない</li>
<li>ALB背後のWebサービスを公開 → <b class="key">ALBをターゲットとするNLB</b>を関連付け</li></ul>""",
d=diag_pl,
ox=[("PrivateLinkは、接続元・先のVPC CIDRが重複していても利用できる。",True,"ENIでコンシューマVPC内のIPを払い出すため重複に影響されない。"),
    ("PrivateLinkのエンドポイントサービスは、ALBを直接ターゲットにして作成する。",False,"エンドポイントサービスはNLB（またはGWLB）が前提。ALBを使う場合はALBをターゲットとするNLBを前段に置く。")]))
L[1].append(dict(t="PrivateLinkの利用パターン", h=
"""<p>ユースケースと選択。</p>"""
+tbl([["要件","解"],
["顧客とIPが重複するSaaSを提供","NLB背後で**エンドポイントサービス**公開、顧客に接続許可"],
["多数のBUから共有サービスVPCを利用","共有サービス側で公開＋各VPCにエンドポイント（拡張性高）"],
["CIDR重複のパートナーVPCへ接続","パートナーがNLB背後で公開、自VPCにエンドポイント作成"],
["買収で重複したVPCからMarketplaceへ","インターフェイスエンドポイント（重複に無関係）"],
["ECS上アプリを他アカウントへ公開","ECSのNLB → エンドポイントサービス"],
["SaaSをAWS顧客＋オンプレ顧客へ","AWS顧客は**PrivateLink**、オンプレ顧客は**VPN**（VPC内のルーターで終端）"],
["APIを各アカウントのNLB背後サービスへ","API Gateway **VPCリンク**＋エンドポイントサービス"]])
+"""<ul><li>VPC LinkはREST APIでNLB、HTTP APIでALB/NLBを指定</li>
<li>新AZでエンドポイント作成不可 → <b class="key">プロバイダのNLBがそのAZで有効</b>になっていない</li></ul>""",
ox=[("新しいAZにSaaS用インターフェイスエンドポイントを作れない場合、提供側NLBがそのAZで有効になっていないことが原因となる。",True,"エンドポイントはサービスが提供されるAZにのみ作れる。")]))

# ---------- L04 VPCエンドポイント ----------
L = ("VPCエンドポイント", [])
LESSONS.append(L)
L[1].append(dict(t="ゲートウェイ型とインターフェイス型", h=
"""<p>VPCからAWSサービスへIGW/NAT無しで到達する2方式。</p>"""
+tbl([["項目","ゲートウェイ型","インターフェイス型"],
["対象","**S3・DynamoDBのみ**","多数のAWSサービス・PrivateLink"],
["実体","ルートテーブルのエントリ（プレフィックスリスト）","サブネット内の**ENI**＋SG"],
["料金","**無料**","時間課金＋データ処理料"],
["オンプレ/ピア/TGWから","**不可**","**可**（DX/VPN経由でENIのIPへ）"],
["DNS","S3の通常名のまま","プライベートDNSまたはエンドポイント固有名"]])
+"""<ul><li>プライベートサブネットのEC2→S3/DynamoDBのコスト最小：<b class="key">ゲートウェイ型</b>＋ルートテーブル関連付け</li>
<li>同じ構成でSQSは<b class="key">インターフェイス型</b></li>
<li>VPC内はゲートウェイ型、オンプレ(VPN/DX)からS3 → <b class="key">S3インターフェイス型</b>＋オンプレDNSでそのIPに解決。VPC側はゲートウェイ型を継続可</li></ul>""",
ox=[("オンプレミスからDX経由でS3へプライベートに到達するため、S3ゲートウェイエンドポイントを利用できる。",False,"ゲートウェイ型はVPC内からのみ。オンプレ等からは<b class=\"key\">S3インターフェイス型</b>を使う。"),
    ("S3とDynamoDBは、無料のゲートウェイ型エンドポイントを利用できる。",True,"ゲートウェイ型の対象はこの2サービス。")]))
L[1].append(dict(t="プライベートDNSとトラブル", h=
"""<h5>プライベートDNSの条件</h5>
<ul><li>VPCの<b class="key">enableDnsSupport</b>と<b class="key">enableDnsHostnames</b>を有効</li>
<li>エンドポイントの「プライベートDNS名を有効化」→ サービス既定名がエンドポイントのプライベートIPに解決</li></ul>
<h5>到達不可のチェックリスト</h5>"""
+tbl([["確認点","内容"],
["エンドポイントの有無","SQS/KMS/ログ等は**インターフェイス型**が必要（パブリックサブネット無しのVPC）"],
["SG","エンドポイントのSGで**TCP 443**を許可"],
["DNS","DNSサポート/ホスト名・プライベートDNS有効"],
["IAM","ロール権限不足（エンドポイントポリシーも）"],
["ルート","ゲートウェイ型はサブネットのルートテーブルへ関連付け"]])
+"""<ul><li>NAT GW撤去後もCloudWatchエージェント継続 → <b class="key">logs と monitoring</b> のインターフェイスエンドポイント＋SGで443＋ルートテーブル/サブネット設定</li>
<li>Session Manager（インターネットなしEC2）→ <b class="key">ssm / ssmmessages / ec2messages</b> の3エンドポイント＋SSM Agent＋IAM</li></ul>""",
ox=[("エンドポイントのプライベートDNSを使うには、VPCのDNSサポートとDNSホスト名の両方が有効である必要がある。",True,"両属性が有効でないとプライベートDNS名がエンドポイントIPに解決されない。")]))
diag_hub = """@startuml
!include <awslib/AWSCommon>
!include <awslib/Compute/all.puml>
!include <awslib/NetworkingAndContentDelivery/all.puml>
rectangle "共有サービスVPC" {
  VPCEndpoints(ep, "インターフェイス\\nエンドポイント集約", " ")
  rectangle "Route 53 プライベートホストゾーン\\n(サービス名→エンドポイント)" as phz
}
TransitGateway(tgw, "Transit Gateway", " ")
rectangle "スポークVPC×多数" { EC2(sp, "EC2", " ") }
sp -right-> tgw
tgw -right-> ep
phz .up.> sp : 各スポークVPCに関連付け
@enduml"""
L[1].append(dict(t="エンドポイントの集約とハイブリッドDNS", h=
"""<p>数百VPCでNAT/公開経路を撤廃し、<b>運用負荷を低く</b>する設計。</p>
<ul><li>共有サービスVPCに必要な<b class="key">インターフェイスエンドポイントを集約</b>し、スポークは<b class="key">TGW経由</b>で利用</li>
<li>各スポークVPCで名前解決させるため、サービス名のプライベートホストゾーンを作り<b>エンドポイントへのエイリアス</b>を登録、各VPCに関連付け（別アカウントは関連付け認可）</li>
<li>エンドポイント自体のプライベートDNS機能は、そのVPC内のみ有効</li>
<li>KMS等も同様：共有アカウントで作成しDNS解決を共有</li></ul>"""
+tbl([["オンプレからの名前解決","方法"],
["Route 53 **Resolverインバウンドエンドポイント**","オンプレDNSからVPCのプライベートDNSを問い合わせ"],
["Resolverルール共有","**RAM**で他アカウントへ共有"]])
+"""<ul><li>S3インターフェイスエンドポイントのオンプレ利用はオンプレDNSでエンドポイントIPへ解決させる</li></ul>""",
d=diag_hub,
ox=[("スポークVPCにエンドポイントを集約するだけで、各スポークVPCのDNSは自動的に集約エンドポイントへ解決される。",False,"プライベートDNSは作成VPC内のみ。スポークで解決させるにはプライベートホストゾーン等でDNS解決を共有する必要がある。")]))

# ---------- L05 RAM/共有 ----------
L = ("AWS RAMとリソース共有", [])
LESSONS.append(L)
L[1].append(dict(t="AWS RAMとVPC共有", h=
"""<p><b>RAM</b>はリソースを他アカウント/OU/組織と共有。Organizations連携で共有有効化すると受諾不要。</p>"""
+tbl([["共有できる主なリソース","用途"],
["**サブネット**（VPC共有）","複数アカウントが同一VPCにリソースを作成"],
["**Transit Gateway**","アカウント間でTGWを共有"],
["**マネージドプレフィックスリスト**","SG/ルートでCIDRを一元管理"],
["Route 53 Resolverルール","DNS転送ルール配布"],
["**IPAMプール**","CIDR払い出しの権限委譲"],
["Network Firewallポリシー など",""]])
+"""<h5>VPC共有の役割分担</h5>
<ul><li>所有者：VPC・サブネット・ルートテーブル・NACL・IGW/NAT/EIGWを管理</li>
<li>参加者：共有サブネット内にEC2等を作成。SGは各自のもの。<b class="key">サブネット変更不可</b></li>
<li>デフォルトVPCのサブネットは共有不可。共有対象は<b>サブネット</b>であってVPC全体ではない</li></ul>
<ul><li>ネットワークアカウントで集中管理＋IPv4/IPv6両対応 → サブネットをRAM共有、IGW/EIGW/NAT GWで外向き経路を整備</li></ul>""",
ox=[("VPC共有で、参加者アカウントは共有サブネットのルートテーブルを変更できる。",False,"ルートテーブル・サブネット等のネットワーク設定は所有者のみ。参加者はリソース作成のみ。")]))
L[1].append(dict(t="マネージドプレフィックスリスト", h=
"""<p>CIDRの集合に名前を付けて再利用する機能。</p>"""
+tbl([["項目","内容"],
["種類","カスタマー管理 / AWS管理（S3等）"],
["参照先","**SGルール・ルートテーブル・TGWルートテーブル**など"],
["バージョン","変更ごとにバージョン管理、旧版へロールバック可"],
["最大エントリ数","作成時に指定。SG参照時は**最大エントリ数分**がルール数に計上"],
["共有","**RAM**で組織/アカウントへ"]])
+"""<ul><li>オンプレIPv4一覧をバージョン管理しつつ組織内共有 → <b class="key">カスタマー管理プレフィックスリスト＋RAM</b></li>
<li>パートナーIPが増えるたびに各アカウントのSGを更新している → 共有PLをSGが参照すれば<b class="key">リスト更新だけ</b>で全SGに反映</li></ul>""",
ox=[("共有したプレフィックスリストを更新すれば、それを参照する各アカウントのSGルールにも反映される。",True,"SGはリストを参照するため、リスト更新のみで追従する。")]))
L[1].append(dict(t="VPC IPAMとSCP", h=
"""<p><b>IPAM</b>はIPアドレス計画・払い出し・監視を自動化。</p>"""
+tbl([["要素","内容"],
["スコープ","プライベート / パブリック"],
["プール","階層構造。割当ルール（ネットマスク範囲・タグ必須等）"],
["組織連携","委任管理者を設定、**RAMでプール共有**"],
["監視","CIDR使用状況・**重複検出**・非準拠の可視化"],
["BYOIP","パブリックプールで管理"]])
+"""<h5>IPAMプール由来のCIDR以外を禁止</h5>
<ul><li><b class="key">SCP</b>で CreateVpc / AssociateVpcCidrBlock を拒否し、条件キー <b class="key">ec2:Ipv4IpamPoolId</b> が許可プールでなければ拒否</li>
<li>SCPはガードレール（許可の上限）で、IAMのように権限を付与しない</li></ul>""",
ox=[("IPAMプール以外のCIDRでVPC作成することを防ぐには、SCPで ec2:Ipv4IpamPoolId 条件を用いる。",True,"Organizations SCPでCreateVpc等に条件を付けて拒否する。")]))
L[1].append(dict(t="マルチアカウント接続の運用", h=
"""<h5>Direct Connect Gateway と複数アカウント</h5>
<ul><li>DXGWは<b class="key">複数アカウントのVGW/TGWを関連付け</b>可能（所有者側の関連付け承認）。<b>RAMではなく関連付け提案</b>で行う</li>
<li>単一リージョンで10Gbps DXを複数アカウントで共有しコスト低減 → DXGW＋各アカウントのプライベートVIF/関連付け（ホスト型VIFの割当も可）</li></ul>
<h5>自動化</h5>"""
+tbl([["要件","方法"],
["新規アカウントをTGWへ自動接続","Control Tower ライフサイクルイベント → **EventBridge → Lambda/CloudFormation**"],
["複数アカウントへの展開","**StackSets** / CDK Pipelines"]])
+"""<ul><li>TGWは**RAM共有**＋自動承認で受け入れ作業を削減</li></ul>""",
ox=[("Direct Connect Gatewayは、複数アカウントのVGWやTGWを関連付けられる。",True,"関連付け提案・承認で別アカウントのゲートウェイも関連付け可能。")]))

CT = [
ct("次の問いに答えなさい。（1つ選択）",
"3つのVPC間で、ノード同士のスループットを最大化したい。TGWやVPNのボトルネックを避けたい。最も適切な構成はどれか。",
["Transit Gatewayにすべてのアタッチメント","VPC間のフルメッシュVPCピアリング","VPC間をSite-to-Site VPNで接続","各VPCにNATゲートウェイを置く"],
2,"VPCピアリングは帯域制限がなく、中継点も無いため最大スループットが得られる。3VPCならフルメッシュも現実的。推移的ルーティングは不可なので全組合せが必要。",
"VPCピアリングの基本と制約"),
ct("次の問いに答えなさい。（1つ選択）",
"IPが顧客のVPCと重複しているSaaSを、インターネットを経由せずに顧客へ提供したい。最も適切な構成はどれか。",
["VPCピアリングを顧客ごとに作成","Transit Gatewayで顧客VPCを接続","サービスをNLB背後に置き、PrivateLinkのエンドポイントサービスとして公開し、顧客に接続許可を与える","顧客ごとにSite-to-Site VPNを作成"],
3,"PrivateLinkはCIDR重複の影響を受けず、NLB背後のサービスを公開できる。ピアリング/TGWは重複CIDR不可。",
"PrivateLinkの構成要素\nPrivateLinkの利用パターン"),
ct("次の問いに答えなさい。（1つ選択）",
"VPCに新しいAZのサブネットを追加し、そこへEC2を配置した。このVPCは共有TGWにアタッチ済みだが、新サブネットからTGW経由の通信ができない。対処はどれか。",
["TGWのルートテーブルにデフォルトルートを追加","アタッチメントに新しいAZのサブネットを追加する","RAM共有を再作成する","新サブネットにEIPを割り当てる"],
2,"TGWアタッチメントは指定サブネットにENIを作る。新AZのサブネットは明示的にアタッチメントへ追加しないとそのAZから届かない。",
"TGWアタッチメントとAZの注意点"),
ct("次の問いに答えなさい。（1つ選択）",
"プライベートサブネットのEC2から、インターネットを経由せずにS3とDynamoDB、SQSを使いたい。正しい組合せはどれか。",
["S3・DynamoDB・SQS すべてゲートウェイ型","S3・DynamoDBはゲートウェイ型、SQSはインターフェイス型","S3・DynamoDBはインターフェイス型、SQSはゲートウェイ型","すべてNATゲートウェイ"],
2,"ゲートウェイ型の対象はS3とDynamoDBのみ。SQSはインターフェイス型を使う。",
"ゲートウェイ型とインターフェイス型"),
ct("次の問いに答えなさい。（1つ選択）",
"オンプレミスから、パブリックIPを使わずにDirect ConnectまたはVPN経由でS3にアクセスしたい。VPC内EC2は引き続きコストを抑えたい。正しい構成はどれか。",
["S3ゲートウェイエンドポイントを作成し、オンプレのルーターから参照させる","S3インターフェイスエンドポイントを作成しオンプレDNSでそのIPに解決させる。VPC側はゲートウェイ型を継続","NATゲートウェイを追加する","S3バケットをパブリックにする"],
2,"ゲートウェイ型はVPC外（オンプレ・ピア・TGW）から使えない。インターフェイス型ならENIのプライベートIPへDX/VPN経由で到達できる。",
"ゲートウェイ型とインターフェイス型\nエンドポイントの集約とハイブリッドDNS"),
ct("次の問いに答えなさい。（2つ選択）",
"エンドポイントを導入後、VPC内からAWSサービスに接続できなくなった。復旧に必要な対応を2つ選べ。",
["VPCのDNSサポートとDNSホスト名を有効にし、エンドポイントのプライベートDNSを有効にする","エンドポイントのSGでTCP 443を許可する","VPCピアリングを追加する","NATゲートウェイを削除する","EIPを割り当てる"],
[1,2],"プライベートDNSにはenableDnsSupport/enableDnsHostnamesが必要。インターフェイスエンドポイントのSGでHTTPS(443)を許可する。",
"プライベートDNSとトラブル",multi=2),
ct("次の問いに答えなさい。（1つ選択）",
"数百のVPCがNAT経由でAWSサービスを使っている。公開エンドポイント不要・運用負荷低めで移行したい。最も適切なのはどれか。",
["各VPCに個別でインターフェイスエンドポイントを作成","共有サービスVPCにエンドポイントを集約し、TGW経由で共有、DNSはホストゾーン関連付け等で解決させる","全VPCをフルメッシュピアリング","全VPCにVPNを張る"],
2,"エンドポイントを集約しTGWで共有すれば台数・コスト・運用が削減できる。DNS解決の共有が必要。",
"エンドポイントの集約とハイブリッドDNS"),
ct("次の問いに答えなさい。（1つ選択）",
"オンプレのIPv4リスト（頻繁に更新）をバージョン管理し、組織内の全アカウントのSGで共通利用したい。最も適切なのはどれか。",
["各アカウントのSGに手動でCIDRを入力","カスタマー管理プレフィックスリストを作り、RAMで組織に共有してSGから参照する","S3にリストを置きLambdaで毎日更新","Route 53に登録"],
2,"プレフィックスリストはバージョン管理でき、RAMで共有しSGから参照可能。更新はリストのみで全SGに反映。",
"マネージドプレフィックスリスト"),
ct("次の問いに答えなさい。（1つ選択）",
"組織内のアカウントが、割り当て済みIPAMプール由来以外のCIDRでVPCを作れないようにしたい。最も適切な方法はどれか。",
["IPAMプールをRAMで共有するだけ","Organizations SCPで、IPAMプールIDの条件（ec2:Ipv4IpamPoolId）を満たさない CreateVpc / AssociateVpcCidrBlock を拒否する","CloudWatchアラームで通知する","各アカウントのIAMユーザーに口頭で周知"],
2,"RAM共有は利用可能にするだけで強制はできない。SCPで条件キーによる拒否を行うとガードレールになる。",
"VPC IPAMとSCP"),
ct("次の問いに答えなさい。（3つ選択）",
"ネットワークアカウントでVPCを集中管理し、他チームのアカウントにIPv4/IPv6の外向き通信環境を提供したい。適切な対応を3つ選べ。",
["IPv4/IPv6対応のVPCとサブネットを作成する","サブネットをAWS RAMで他アカウントに共有する","各チームのアカウントでVPCピアリングを承諾する","IPv6にはEgress-only IGW、IPv4にはNAT GWで外向き経路を作る","サブネットごとにDirect Connectを引く"],
[1,2,4],"VPC共有（サブネットのRAM共有）で集中管理でき、外向きはIPv4=NAT GW、IPv6=Egress-only IGWで構成する。",
"AWS RAMとVPC共有",multi=3),
]
