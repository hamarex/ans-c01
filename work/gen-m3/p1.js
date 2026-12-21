module.exports = q => {
q(147,'EKS 上の Pod で動作するアプリケーションが、クライアントの送信元 IP アドレスをそのまま参照する必要がある。アプリは L4 (TCP) で公開し、アプリの改修は行わない。',
['Service を type LoadBalancer (NLB) で公開し、externalTrafficPolicy を Local に設定する','Service の externalTrafficPolicy を Cluster に設定する','ALB を Ingress で公開し、アプリで X-Forwarded-For を解析する','CloudFront を前段に置き、Pod へ直接転送する'],[1],
'externalTrafficPolicy: Local は別ノードへの転送と kube-proxy の SNAT を行わず、クライアント IP が Pod まで保持される。Cluster は SNAT でノード IP に置換される。ALB は L7 で、アプリ側の解析が必要（改修不可の要件に反する）。CloudFront も送信元は CloudFront になる。',
['u|users|クライアント','nlb|nlb|NLB','eks|eks|EKS Pod'],['u>nlb','nlb>eks:送信元IP保持(Local)']);
q(148,'オンプレミスのアプリケーションから、インターネットを経由せず、パブリック IP アドレスも使わずに Amazon S3 へアクセスしたい。オンプレミスと VPC は Direct Connect (プライベート VIF) で接続済みである。',
['VPC に S3 ゲートウェイエンドポイントを作成し、オンプレミスから同エンドポイントを経由する','VPC に S3 インターフェイスエンドポイントを作成し、オンプレミス DNS でエンドポイント固有の DNS 名/IP に解決してプライベート VIF 経由でアクセスする','パブリック VIF を作成し、S3 のパブリック IP へアクセスする','NAT ゲートウェイとインターネットゲートウェイを経由して S3 にアクセスする'],[2],
'ゲートウェイエンドポイントは VPC 内のルートテーブルでのみ有効で、DX/VPN 経由のオンプレミスからは使えない。インターフェイスエンドポイントは VPC 内にプライベート IP の ENI を持つため、プライベート VIF 経由でオンプレミスから到達できる。パブリック VIF は AWS のパブリック IP、NAT/IGW はインターネット経由で要件に反する。',
['onp|onp|オンプレミス','dx|dx|DX プライベートVIF','vpce|vpce|S3 インターフェイスEP','s3|s3|S3'],['onp>dx','dx>vpce','vpce>s3']);
q(149,'米国と欧州の 2 拠点が Direct Connect でそれぞれ同一の Direct Connect ゲートウェイ (DXGW) に接続されている。両拠点間を AWS バックボーン経由のプライベート接続にしたい。運用負荷を最小にする方法は。',
['各リージョンに Transit Gateway を作成してピアリングする','拠点間にインターネット VPN を新設する','DXGW に接続している既存のプライベート VIF で SiteLink を有効にする','パブリック VIF を追加し拠点間 VPN を構築する'],[3],
'SiteLink は DXGW に接続されたプライベート/トランジット VIF 上で有効化でき、DX ロケーション間を VPC を介さず AWS グローバルネットワーク経由で直接つなぐ。既存 VIF の設定変更のみで済み最も運用負荷が低い。他は新規構築が必要で過剰。',
['us|onp|米国拠点','eu|onp|欧州拠点','dxgw|dxgw|DXGW'],['us<>dxgw:VIF(SiteLink)','dxgw<>eu:VIF(SiteLink)']);
q(150,'ロンドン拠点から AWS (VGW 接続の Site-to-Site VPN) へのレイテンシが大きい。インターネットの混雑を避けて遅延を下げたい。',
['Transit Gateway をターゲットにした新規 VPN 接続を、アクセラレーション有効で作成する','既存の VGW 接続の VPN でアクセラレーションを有効にする','VGW の前段に Global Accelerator を配置する','CloudFront を VPN の前段に配置する'],[1],
'アクセラレーテッド VPN は Global Accelerator のエッジ経由で AWS に接続でき、Transit Gateway ターゲットの VPN でのみ使え、作成時に指定する (既存 VPN や VGW 接続は後から変更不可)。GA/CloudFront を VPN の前段に置くことはできない。',
['cgw|cgw|ロンドン CGW','ga|ga|AWS エッジ(GA)','tgw|tgw|Transit Gateway','vpc|vpc|VPC'],['cgw>ga:Accelerated VPN','ga>tgw','tgw>vpc']);
q(151,'米国と欧州の各データセンターから、両リージョンの VPC と他方のデータセンターまで低遅延で相互接続したい。米国側は Transit Gateway・DXGW・トランジット VIF が構築済みである。',
['両データセンター間をインターネット VPN で接続する','1 つの DXGW に両リージョンの VGW を関連付ける','欧州側に新しい TGW、DXGW、トランジット VIF を用意し、TGW 同士をピアリングして SiteLink を有効にする','パブリック VIF を追加し VPN で相互接続する'],[3],
'欧州側にも TGW + DXGW + トランジット VIF を構築し、リージョン間は TGW ピアリング (AWS バックボーン)、DC 間は SiteLink で AWS バックボーン経由に接続する。インターネット VPN は低遅延を保証できず、VGW は複数リージョンに跨る全接続を実現しない。',
['us|onp|米国DC','tgwu|tgw|TGW 米国','tgwe|tgw|TGW 欧州','eu|onp|欧州DC'],['us>tgwu:トランジットVIF','tgwu<>tgwe:ピアリング','tgwe>eu:トランジットVIF','us<>eu:SiteLink']);
q(152,'ネットワークリソースの構成変更の監視、ポリシー準拠の確認、構成履歴の取得を行い、非準拠は自動で是正したい。',
['AWS CloudTrail のみを有効にする','VPC フローログを有効にする','AWS Config でリソースを記録し、Config ルールと自動修復アクションを設定する','AWS Trusted Advisor を定期確認する'],[3],
'AWS Config は構成の記録・履歴、Config ルールによる準拠評価、SSM Automation による修復を提供する。CloudTrail は API 履歴のみで準拠評価しない。フローログはトラフィック記録、Trusted Advisor は推奨チェックで構成履歴・自動修復の要件を満たさない。',
['res|vpc|ネットワークリソース','cfg|cfg|AWS Config','rule|auto|修復(SSM Automation)'],['res>cfg:記録','cfg>rule:非準拠で修復']);
q(153,'ENI に複数のセカンダリ IP が割り当てられた EC2 がある。VPC フローログで、パケット本来の宛先 IP を確認したい。',
['カスタム形式でパケットレベルの宛先 pkt-dstaddr を含める','既定形式の dstaddr を参照する','VPC のフローログ集約間隔を 1 分にする','Traffic Mirroring を有効にする'],[1],
'dstaddr は ENI のプライマリ IP が出力されることがある。pkt-dstaddr (カスタム形式) は元のパケットの宛先 IP を示す。集約間隔変更は IP 表示に無関係。Traffic Mirroring は不要に大掛かり。',
['ec2|ec2|EC2 (セカンダリIP)','fl|fl|フローログ(pkt-dstaddr)','cwl|cwl|CloudWatch Logs'],['ec2>fl','fl>cwl']);
q(154,'単一の NAT ゲートウェイから同一の宛先 IP・ポートへ大量の UDP 接続を張るアプリで、一部の通信が失敗する。NAT ゲートウェイの ErrorPortAllocation メトリクスが増加している。原因は何か。',
['NAT ゲートウェイの帯域上限を超えた','セキュリティグループが UDP を拒否している','NAT ゲートウェイが同一宛先に対して新しい送信元ポートを割り当てられない','NAT ゲートウェイに Elastic IP が未関連付けである'],[3],
'NAT ゲートウェイは宛先 (IP/ポート/プロトコル) ごとに約 55,000 の同時接続が上限で、超過すると送信元ポート枯渇で ErrorPortAllocation が増える。対策は NAT ゲートウェイの追加や宛先分散。帯域超過は別メトリクス、SG は NAT GW に無く、EIP 未関連付けなら全通信が失敗する。',
['ec2|ec2|アプリ','nat|nat|NAT GW','cw|cw|ErrorPortAllocation','dst|srv|同一宛先'],['ec2>nat','nat>dst:UDP大量','nat>cw']);
q(155,'拒否リスト登録 IP 宛ての不審な通信がある。NAT ゲートウェイ配下のどのリソースが送信元かを、低コストで特定したい。',
['VPC フローログを CloudWatch Logs に出力し、Logs Insights で宛先 IP を検索する','全インスタンスで Traffic Mirroring を行う','NAT ゲートウェイでパケットキャプチャを実行する','Trusted Advisor の結果を確認する'],[1],
'VPC (または private サブネット) 単位のフローログを CloudWatch Logs に出し、Logs Insights で dstaddr を絞れば srcaddr から送信元を低コストで特定できる。Traffic Mirroring は高コスト、NAT GW でのパケットキャプチャはできない、Trusted Advisor は通信を示さない。',
['ec2|ec2|送信元EC2','nat|nat|NAT GW','fl|fl|フローログ','cwl|cwl|Logs Insights'],['ec2>nat','ec2>fl','fl>cwl']);
q(156,'ALB へのリクエストについて、クライアント IP、ターゲット IP/ポート、User-Agent を含むログを取得・分析したい。最も運用効率が良い方法は。',
['ALB のアクセスログを S3 に出力し、Athena で分析する','VPC フローログを CloudWatch Logs に出力する','CloudTrail のデータイベントを有効にする','ターゲットで tcpdump を取得する'],[1],
'ALB アクセスログは client:port、target:port、user_agent 等を含み、S3 出力＋Athena で分析できる。フローログは L7 情報 (User-Agent) を持たず、CloudTrail は ALB のリクエストを記録せず、tcpdump は運用負荷が高い。',
['u|users|クライアント','alb|alb|ALB','s3|s3|S3 アクセスログ','ath|ath|Athena'],['u>alb','alb>s3','s3>ath']);
q(157,'買収により VPC の CIDR が重複している。両方の VPC から AWS Marketplace のパートナーサービス (PrivateLink 提供) に到達させたい。',
['両 VPC を VPC ピアリングしてサービスへ接続する','両 VPC を Transit Gateway にアタッチする','各 VPC にインターフェイスエンドポイントを作成してサービスに接続する','各 VPC に NAT ゲートウェイを作成する'],[3],
'PrivateLink のインターフェイスエンドポイントは各 VPC 内の ENI を使うため、CIDR 重複の影響を受けない。ピアリングや TGW は CIDR 重複不可 (ルーティング不可)。NAT GW は PrivateLink サービスへの接続手段にならない。',
['v1|vpc|VPC-A (10.0/16)','v2|vpc|VPC-B (10.0/16)','e1|vpce|IF エンドポイント','e2|vpce|IF エンドポイント','svc|plink|パートナーサービス'],['v1>e1','v2>e2','e1>svc','e2>svc']);
q(158,'静的コンテンツ中心の Web アプリ (ALB + Fargate) のレイテンシを低コストで下げたい。CloudFront から ALB までの転送中も暗号化する必要がある。',
['CloudFront を追加し、オリジンプロトコルポリシーを HTTP のみにする','CloudFront を追加し、ALB に ACM 証明書の HTTPS リスナーを設定、オリジンプロトコルを HTTPS のみにする','Global Accelerator を追加する','ALB を複数リージョンに配置する'],[2],
'CloudFront でキャッシュしレイテンシ低減、ALB の HTTPS リスナー (ACM 証明書) と Origin Protocol Policy = HTTPS only でオリジン区間も暗号化できる。HTTP のみは暗号化されない。GA は静的キャッシュをせず高コスト、複数リージョンは高コスト。',
['u|users|ユーザー','cf|cf|CloudFront','alb|alb|ALB (HTTPS)','f|fargate|Fargate'],['u>cf:HTTPS','cf>alb:HTTPS only','alb>f']);
q(159,'多数の VPC を追加する際、各 VPC のルートテーブルにオンプレミス宛て CIDR を個別に追加・更新する手間を減らしたい。',
['カスタマー管理プレフィックスリストに CIDR を集約し、ルートの宛先として参照する','ルートテーブルを全 VPC 分コピーして手動更新する','VPC ピアリングを全 VPC 間に作成する','Lambda で毎回ルートを追加する'],[1],
'カスタマー管理プレフィックスリストをルートテーブルの宛先に指定すれば、リスト内の CIDR 変更が参照している全ルートテーブルに反映される。他は手作業や追加構築が必要で運用負荷が減らない。',
['pl|ram|プレフィックスリスト','v1|vpc|VPC-1 RT','v2|vpc|VPC-2 RT','onp|onp|オンプレ'],['v1>pl:参照','v2>pl:参照','pl>onp']);
q(160,'同一リージョンの複数 VPC と 2 か所のオンプレミス DC を相互接続したい。運用負荷を最小にするには。',
['VPC と DC を 1 対 1 のプライベート VIF で接続する','全 VPC 間をフルメッシュのピアリングで接続し、DC は VPN で接続する','パブリック VIF で全 VPC に接続する','VPC を Transit Gateway にアタッチし DXGW と関連付け、各 DC からトランジット VIF で接続する'],[4],
'TGW に VPC を集約し DXGW と関連付けて、各 DC のトランジット VIF で接続すれば、VPC 追加は TGW アタッチのみ。プライベート VIF 1 対 1 やフルメッシュは構成数が爆発し、パブリック VIF は VPC に到達できない。',
['dc1|onp|DC-1','dc2|onp|DC-2','dxgw|dxgw|DXGW','tgw|tgw|TGW','v|vpc|VPC 群'],['dc1>dxgw:トランジットVIF','dc2>dxgw:トランジットVIF','dxgw>tgw','tgw>v']);
q(161,'EKS 上の 2 つのアプリ間 (Pod IP 同士) の通信のみを VPC フローログで調査したい。',
['既定形式のフローログを VPC 全体に設定する','VPC ピアリングのフローログを有効にする','カスタム形式で pkt-srcaddr/pkt-dstaddr を含め、EKS ノードの ENI に絞ってフローログを作成する','Pod ごとに ENI を作成してフローログを取る'],[3],
'VPC CNI では Pod IP はノード ENI のセカンダリ IP で、既定の srcaddr/dstaddr は ENI のプライマリ IP になる場合がある。pkt-srcaddr/pkt-dstaddr を含むカスタム形式で、ノード ENI に絞ればコストを抑えつつ Pod IP を確認できる。',
['node|eks|EKS ノード ENI','fl|fl|フローログ(pkt-*)','cwl|cwl|CloudWatch Logs'],['node>fl','fl>cwl']);
q(162,'自社 VPC から、CIDR が重複するパートナー VPC 上の Web アプリへプライベートに接続したい。2 つ選択してください。',
['VPC ピアリングを作成する','パートナーが NLB 背後のアプリを VPC エンドポイントサービスとして公開する','自社 VPC にインターフェイスエンドポイントを作成し、そのサービスに接続する','パートナーの VPC に NAT ゲートウェイを追加する','自社とパートナーの VPC を Transit Gateway で接続する'],[2,3],
'PrivateLink (エンドポイントサービス + インターフェイスエンドポイント) は一方向で CIDR 重複の影響を受けない。サービス提供側は NLB (または GWLB) が必要。ピアリングと TGW は CIDR 重複不可、NAT GW は不要。',
['me|vpc|自社VPC','ep|vpce|IFエンドポイント','svc|plink|エンドポイントサービス','nlb|nlb|NLB','web|ec2|Webアプリ'],['me>ep','ep>svc','svc>nlb','nlb>web']);
q(163,'自社とパートナーが別アカウント・別 ASN の Transit Gateway を持つ。最小の変更でこれらを接続したい。',
['TGW 間を Site-to-Site VPN で接続し BGP を構成する','TGW ピアリングアタッチメントを作成して承諾し、両 TGW のルートテーブルに静的ルートを設定する','ルート伝播を有効にして自動学習させる','両 TGW の ASN を同一に変更する'],[2],
'TGW ピアリングはクロスアカウントでも作成でき、ASN が異なっても可能。ただしルート伝播は非対応のため静的ルートが必要。VPN は追加構築が多く、ASN 変更は不要。',
['t1|tgw|自社TGW','t2|tgw|パートナーTGW'],['t1<>t2:ピアリング+静的ルート']);
q(164,'複数のアプリ VPC から、オンプレミスのドメインとプライベートホストゾーンの両方を名前解決したい。',
['各 VPC に EC2 の DNS サーバーを構築する','共有サービス VPC にアウトバウンドエンドポイントと転送ルールを作成し、各アプリ VPC に関連付ける','共有サービス VPC にインバウンドエンドポイントを作成する','オンプレミスのドメインをパブリックホストゾーンに登録する'],[2],
'アウトバウンドエンドポイントと転送ルールでオンプレ宛てクエリを転送し、ルールを各 VPC に関連付け (RAM 共有も可)。PHZ は VPC 関連付けで解決される。インバウンドはオンプレ→AWS 方向。EC2 DNS は運用負荷が高い。',
['app|vpc|アプリVPC','out|res|アウトバウンドEP+ルール','onp|onp|オンプレDNS'],['app>out:ルール関連付け','out>onp:転送']);
q(165,'買収先企業の欧州の Direct Connect と、既存の米国の Direct Connect 間を最小の運用で接続したい。米国側には DXGW とトランジット VIF が構成済み。',
['既存 DXGW に欧州の新しいトランジット VIF を関連付け、SiteLink を有効にする','欧州と米国のオンプレ間にインターネット VPN を構築する','欧州に新たに VGW を作り米国の TGW と接続する','パブリック VIF で相互接続する'],[1],
'欧州の DX で新規トランジット VIF を作成して既存 DXGW に接続し、SiteLink を有効にすれば AWS バックボーン経由で DC 間を直接接続できる。他は追加構築が多く、インターネットや VPC を介する。',
['us|onp|米国DC','eu|onp|欧州DC(買収先)','dxgw|dxgw|既存DXGW'],['us<>dxgw','eu<>dxgw:新VIF','us<>eu:SiteLink']);
q(166,'ALB の HTTPS 通信に、セッションごとに一意のランダムな鍵で暗号化データを保護する追加の保護を導入したい。',
['セキュリティグループで 443 以外を拒否する','AWS Shield Advanced を有効にする','ALB の前段に NLB を追加する','ALB のセキュリティポリシーを、Forward Secrecy をサポートするものに変更する'],[4],
'Forward Secrecy (PFS) はセッションごとの一時鍵 (ECDHE) を使い、秘密鍵が漏れても過去の通信を復号できない。ALB は FS 対応の TLS セキュリティポリシーを選択して実現する。SG/Shield/NLB は鍵の扱いと無関係。',
['u|users|クライアント','alb|alb|ALB (FSポリシー)','acm|acm|ACM 証明書'],['u>alb:TLS ECDHE','acm>alb']);
q(167,'複数チームのアカウントに NLB 背後のマイクロサービスがある。社内クライアントから API 経由で安全に呼び出し、アクセス制御もしたい。',
['各アカウントでエンドポイントサービスを公開し、共有アカウントにインターフェイスエンドポイントを作成。ALB (VPC リンク経由) を API Gateway の統合先とする','全アカウントの VPC を VPC ピアリングし NLB を直接公開する','各 NLB をパブリックにして API キーで制御する','各アカウントで Lambda を介して呼び出す'],[1],
'エンドポイントサービス/インターフェイスエンドポイントでアカウント間をプライベートに接続し、共有アカウントの ALB へ VPC リンクで統合。API Gateway で認証・認可などのアクセス制御ができる。パブリック公開は不要なリスク、ピアリングは CIDR 制約。',
['u|users|社内クライアント','api|apigw|API Gateway','alb|alb|共有ALB','ep|vpce|IFエンドポイント','svc|plink|各チームEPサービス'],['u>api','api>alb:VPCリンク','alb>ep','ep>svc']);
q(168,'3 リージョンの Transit Gateway と、オンプレミスの 4 本の Direct Connect 接続をコスト効率良く結びたい。3 つ選択してください。',
['各 VPC に VGW を作成して接続する','Direct Connect ゲートウェイを作成する','各 DX 接続にトランジット VIF を作成して DXGW に接続する','各 DX 接続にパブリック VIF を作成する','各リージョンに Site-to-Site VPN を作成する','DXGW を 3 つの Transit Gateway と関連付ける'],[2,3,6],
'DXGW はグローバルリソースで、複数リージョンの TGW と関連付けできる (最大 6 つ)。DX 接続ごとにトランジット VIF を作り DXGW に接続する。VGW/パブリック VIF/VPN は構成数やコストが増えるか TGW へ到達できない。',
['onp|onp|オンプレ','dx|dx|DX x4','dxgw|dxgw|DXGW','t1|tgw|TGW R1','t2|tgw|TGW R2','t3|tgw|TGW R3'],['onp>dx','dx>dxgw:トランジットVIF','dxgw>t1','dxgw>t2','dxgw>t3']);
q(169,'2 つの DC それぞれに DX 接続があり、同一 DXGW に接続している。2 本目 (DC-B) はフェイルオーバー専用にし、通常は 1 本目 (DC-A) を使わせたい。',
['2 本目の VIF の BGP 広報を AS パスプリペンドなしでそのままにする','DC-B の BGP ルーターで MED を下げる','DC-B 経由の広報に低ローカルプリファレンスのコミュニティ (7224:7100) を付与し、オンプレ側ルーターでもローカルプリファレンスを下げる','DC-A の接続を停止する'],[3],
'AWS→オンプレ方向は AWS のローカルプリファレンス BGP コミュニティ (7224:7100=低) で経路を優先制御でき、オンプレ→AWS 方向は自ルーターのローカルプリファレンスで制御する。MED は異なる AS 間では DX で意図通り効かない場合があり、接続停止はフェイルオーバーにならない。',
['a|onp|DC-A (優先)','b|onp|DC-B (予備)','dxgw|dxgw|DXGW','v|vpc|VPC'],['a>dxgw:優先','b>dxgw:低LocalPref','dxgw>v']);
q(170,'オンプレミスの DNS リゾルバーを Route 53 Resolver に置き換え、双方向の名前解決を実現したい。3 つ選択してください。',
['Route 53 Resolver インバウンドエンドポイントを作成する','アウトバウンドエンドポイントを作成し、オンプレドメイン宛ての転送ルールを VPC に関連付ける','オンプレ DNS に条件付きフォワーダーを設定し、AWS ドメイン宛てをインバウンドエンドポイントの IP へ転送する','EC2 に BIND サーバーを構築する','オンプレドメインをパブリックホストゾーンに作成する','Resolver のシステムルールを削除する'],[1,2,3],
'AWS→オンプレは「アウトバウンドエンドポイント+転送ルール」、オンプレ→AWS は「インバウンドエンドポイント+オンプレ側の条件付き転送」。EC2 BIND は運用負荷が高く、パブリックホストゾーンはプライベートドメインを公開してしまい、システムルール削除は無関係。',
['onp|onp|オンプレDNS','in|res|インバウンドEP','out|res|アウトバウンドEP+ルール','v|vpc|VPC'],['onp>in:AWSドメイン','in>v','v>out','out>onp:オンプレドメイン']);
q(171,'Auto Scaling グループでネットワークアプライアンスを HA 構成で運用し、BYOIP の Elastic IP を公開用に使う。インスタンス起動時に自動で EIP を関連付けたい。',
['EIP を Auto Scaling グループ自体に割り当てる','起動テンプレートのネットワークインターフェイスに BYOIP アドレスを直接指定する','ルートテーブルに EIP を登録する','起動テンプレートのユーザーデータ (cloud-init) で 2 つ目の ENI を作成/アタッチして EIP を関連付ける'],[4],
'ASG や起動テンプレートでは EIP を直接関連付けできないため、インスタンスロールの権限でユーザーデータから AWS CLI により ENI をアタッチし EIP を関連付ける (またはライフサイクルフック+Lambda)。ルートテーブルに EIP は登録できない。',
['asg|asg|ASG','ec2|ec2|アプライアンス','eip|inet|BYOIP EIP'],['asg>ec2:起動','ec2>eip:ENI+EIP関連付け']);
};
