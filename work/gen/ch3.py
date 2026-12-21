from common import *
H='@startuml\n!include <awslib/AWSCommon>\n!include <awslib/NetworkingAndContentDelivery/all.puml>\n!include <awslib/Compute/all.puml>\n!include <awslib/general/all.puml>\nhide stereotype\n'
c=Ch(3,'Route 53・DNS・ハイブリッドDNS（Resolver）')
q=c.q

c.lesson('Route 53 の基本とルーティングポリシー',['ホストゾーン','レコード','ルーティングポリシー'])
c.page('ホストゾーンとレコードの基本',
 tbl(['項目','要点'],
  ['§パブリックホストゾーン§','インターネット向け。NS/SOAが自動作成され、4つのNSを割り当て'],
  ['§プライベートホストゾーン（PHZ）§','関連付けたVPC内のみ解決'],
  ['§Aliasレコード§','AWSリソース（ALB/NLB/CloudFront/S3静的サイト等）を指す。§ゾーンエイペックスにも可§、クエリ無料、TTLなし、§ヘルス評価§可'],
  ['CNAME','ゾーンエイペックスには§不可§。クエリ課金'])+
 ul('ドメイン登録（レジストラ）とホストゾーン（DNS）は§別機能§','TTLが短いほど変更反映が速いが、クエリ数が増える'),
 [('Aliasレコードは、ゾーンエイペックス（example.com）にも作成できる。',True,'AliasはCNAMEと異なり<b class="key">エイペックスにも設定</b>でき、クエリも無料。'),
  ('CNAMEレコードはゾーンエイペックスに作成できる。',False,'CNAMEはエイペックスに<b class="key">作成できない</b>。ALB等を指す場合はAliasを使う。')])
c.page('ルーティングポリシー一覧',
 tbl(['ポリシー','用途'],
  ['シンプル','1つの値（複数値はランダム返却）'],
  ['§加重§','比率で分散（カナリア、段階移行）'],
  ['§レイテンシー§','ユーザーに§最もレイテンシーが低いリージョン§のレコードを返す'],
  ['§フェイルオーバー§','Active/Passive。§ヘルスチェック必須§'],
  ['§位置情報§','ユーザーの§所在国/地域§で出し分け（コンテンツ制限・言語）。既定レコードを用意'],
  ['ジオプロキシミティ','§地理的近接＋バイアス§で配分'],
  ['IPベース','§クライアントのCIDR§で応答を分ける'],
  ['複数値回答','最大8つの§正常な§レコードを返す'])+
 p('¦ひっかけ¦：位置情報＝「どこにいるか」、レイテンシー＝「どこが速いか」。地理的に近い≠最速とは限らない。'),
 [('レイテンシールーティングは、ユーザーの所在国に基づいて応答を決める。',False,'<b class="key">位置情報</b>ルーティングが所在地ベース。レイテンシーは測定された遅延が最小のリージョンを返す。')])
c.page('レイテンシールーティングと複数リージョン',
 ul('各リージョンのALB/NLBに§Aliasレコード（レイテンシー）§を作成し、リージョンを指定','§ターゲットの正常性を評価（Evaluate Target Health）§を有効化→異常リージョンを除外し§次に近いリージョン§へ','ゲームサーバー/IoTなど世界各地のクライアント→最寄りエンドポイントへ誘導し短縮','リージョン追加時は同名・別リージョンのレコードを追加するだけ')+
 p('ヘルスチェックを付けないと障害リージョンにも応答し続ける。'),
 [('レイテンシールーティングでターゲットの正常性評価を有効にすると、異常なリージョンは応答から除外される。',True,'<b class="key">Evaluate Target Health</b>により、異常ターゲットを除外して次善リージョンへ誘導する。')],
 diagram=H+'Users(u1, "Users (Asia)", "")\nUsers(u2, "Users (EU)", "")\nRoute53(r53, "Route 53\\nLatency + Evaluate Target Health", "")\nrectangle "ap-northeast-1" {\n  ELBApplicationLoadBalancer(alb1, "ALB", "")\n}\nrectangle "eu-west-1" {\n  ELBApplicationLoadBalancer(alb2, "ALB", "")\n}\nu1 --> r53\nu2 --> r53\nr53 --> alb1\nr53 --> alb2\n@enduml')

c.lesson('ヘルスチェックとフェイルオーバー',['ヘルスチェック','フェイルオーバー','CloudFront組合せ'])
c.page('Route 53ヘルスチェック',
 tbl(['種類','内容'],
  ['エンドポイント監視','HTTP/HTTPS/TCPで§外部のヘルスチェッカー§が監視。間隔30秒（高速10秒）、失敗閾値1〜10'],
  ['§計算済み§','複数のヘルスチェックをAND/OR/Nで集約'],
  ['§CloudWatchアラーム§','メトリクス状態を連動。§プライベート/VPC内§リソースの監視に使う'])+
 ul('ヘルスチェッカーは§VPC内のプライベートIPに到達不可§→CloudWatchアラーム方式','文字列一致（応答本文の先頭5120バイト）も可','失敗検知時間≒§間隔×失敗閾値§。高速(10秒)×3=約30秒'),
 [('パブリックなヘルスチェックでVPC内のプライベートEC2を直接監視できる。',False,'外部チェッカーはプライベートIPに到達できない。<b class="key">CloudWatchアラーム</b>と連動させる。')])
c.page('フェイルオーバー構成',
 ul('プライマリ/セカンダリの§フェイルオーバーレコード§。プライマリに§ヘルスチェック§を関連付け','Aliasなら§Evaluate Target Health§で個別ヘルスチェック不要','切替え時間：検知時間（間隔×閾値）＋§TTL§。1分以内→§高速ヘルスチェック＋短TTL§','セカンダリに§S3静的サイト§や§別リージョン§を指定可','パブリックでの設定。PHZでも可（CloudWatchアラーム連動）')+
 p('オンプレのDNSとのハイブリッドでもフェイルオーバー先を§Resolver§経由で到達可能にしておく。'),
 [('フェイルオーバールーティングでは、プライマリにヘルスチェックを関連付ける必要がある。',True,'ヘルスチェックまたは<b class="key">Evaluate Target Health</b>が異常検知の条件になる。')])
c.page('CloudFrontとRoute 53の組合せ',
 ul('CloudFrontディストリビューションへ§Aliasレコード§','欧州拡大で低遅延：§CloudFront＋オリジンはリージョンごと§','位置情報ルーティングでオリジンDNS名を出し分け（地域別コンテンツ）','GET/POST対応・動的コンテンツもCloudFrontで高速化（§許可メソッド設定§）','オリジンフェイルオーバー：Route 53のヘルスチェック＋フェイルオーバー、またはCloudFront§オリジングループ§')+
 p('数分でなく§1分以内§の切替えが必要なら、高速ヘルスチェック＋短TTLを選ぶ。'),
 [('CloudFrontへのレコードは、CNAMEではなくAliasで作成するのが推奨である。',True,'エイペックス対応・クエリ無料の<b class="key">Aliasレコード</b>を使う。')])

c.lesson('プライベートホストゾーンとドメイン管理',['PHZ','マルチアカウント','委任','ドメイン移管'])
c.page('PHZとスプリットホライズンDNS',
 ul('PHZは§VPCに関連付け§て解決。VPCの§enableDnsSupport§と§enableDnsHostnames§を§true§にする','§スプリットホライズン§：同名のパブリックゾーンとPHZを用意→VPC内はプライベートIP、外部はパブリックIP','VPCに関連付けたPHZのレコードが、同名パブリックゾーンより§優先§','PHZのレコードに§ALBへのAlias§も可','PHZは§ヘルスチェックを直接使えない§（CloudWatchアラーム経由）')+
 p('¦ひっかけ¦：DNS属性が無効だとPHZは解決されない。'),
 [('PHZを利用するには、VPCのenableDnsSupportとenableDnsHostnamesを有効にする。',True,'両方の<b class="key">DNS属性を有効</b>にしないとPHZが機能しない。')],
 diagram=H+'Users(ext, "Internet user", "")\nrectangle "VPC (PHZ associated)" {\n  EC2(app, "Internal EC2", "")\n}\nRoute53(pub, "Public hosted zone\\napp.example.com -> Public IP", "")\nRoute53(priv, "Private hosted zone\\napp.example.com -> Private IP", "")\next --> pub\napp --> priv\n@enduml')
c.page('マルチVPC・マルチアカウントのPHZ',
 ul('1つのPHZを§複数VPC・複数リージョン§に関連付け可（共通サフィックス aws.example.com を全リソースに適用）','§他アカウントのVPC§に関連付け：PHZ所有アカウントで§関連付け承認（authorization）§作成→VPC所有アカウントで§関連付け実行§（CLI/API）','アカウントごとに自律管理：各アカウントが§サブドメイン用PHZ§を持ち、中央のVPC/Resolverで統合','多数VPC/アカウント共有→§Route 53 Profiles§でPHZ・Resolverルールをまとめて共有')+
 p('オンプレから example.internal を解決：共有アカウントの§Resolverインバウンド§＋PHZのVPC関連付け＋権限委任。'),
 [('他アカウントのVPCをPHZに関連付けるには、PHZ所有側で関連付け承認を作成する必要がある。',True,'所有側で<b class="key">関連付け承認</b>を作成し、VPC側アカウントが関連付けを実行する。')])
c.page('サブドメイン委任',
 ul('例：本番アカウントのexample.com配下の§stg.example.com§をステージングアカウントで自由に管理','手順：①ステージングに§サブドメイン用ホストゾーン§作成→②本番のゾーンに、そのゾーンの§NSレコード§（4つ）を追加','委任後のレコード管理は§ステージング側で完結§','別アカウントでサブドメイン運用：新HZにレコード作成＋親側に§委任用NS§')+
 p('親側にNSがないと解決できない。ゾーンエイペックスのNSのみ登録しても委任にならない。'),
 [('サブドメインを別アカウントで管理するには、親ゾーンにサブドメインゾーンのNSレコードを追加する。',True,'親ゾーンに<b class="key">NSレコード</b>を追加して委任する。')])
c.page('DNS/ドメインのRoute 53移行',
 ul('DNSプロバイダーとレジストラをダウンタイムなしで移行する順序','①Route 53に§ホストゾーン作成＆既存レコードをコピー§','②（TTL短縮後）レジストラの§ネームサーバーをRoute 53へ変更§','③伝播完了後、§ドメイン登録を移管§（ロック解除・認証コード）')+
 p('先にレコードを移さずNSを切り替えると解決失敗が発生する。'),
 [('Route 53へ移行する際は、ネームサーバー変更を先に行い、後からレコードをコピーする。',False,'<b class="key">先にレコードをコピー</b>してからネームサーバーを切替える。')])

c.lesson('Route 53 Resolver とハイブリッドDNS',['VPCリゾルバー','エンドポイント','転送ルール','設計パターン'])
c.page('VPCリゾルバーとDHCPオプションセット',
 ul('VPCには標準で§Route 53 Resolver（AmazonProvidedDNS）§：VPC CIDRのベース+2（と169.254.169.253）','EC2のDNSは通常§デフォルトのVPCリゾルバー§を参照。EC2上に自前DNSを置くとピークで限界→置換','§DHCPオプションセット§：VPC内のドメイン名・DNSサーバーを指定（既定は AmazonProvidedDNS）','オンプレDNSへ直接向けるより、§Resolverのアウトバウンド§で条件付き転送が推奨','リゾルバーはPHZ・VPCエンドポイントDNS・パブリックDNSを自動で解決')+
 p('1ENIあたり約§1,024クエリ/秒§の上限あり。'),
 [('VPC内EC2のDNS参照先は、通常AmazonProvidedDNSのままにしてResolverルールで転送先を制御する。',True,'DNSを置換せず<b class="key">デフォルトVPCリゾルバー</b>＋転送ルールで制御する。')])
c.page('インバウンド/アウトバウンドエンドポイント',
 tbl(['種類','方向','用途'],
  ['§インバウンド§','オンプレ→VPC','オンプレDNSがAWS側（PHZ等）を引く。§エンドポイントのIP§へ転送'],
  ['§アウトバウンド§','VPC→オンプレ','VPCがオンプレ名を引く。§転送ルール§で転送先指定'])+
 ul('ENIを§2つ以上のAZ§に配置。SGで§UDP/TCP 53§を許可','接続経路は§VPN/DX§が前提','移行期間が短い→VPN＋アウトバウンドのみで最小構成','オンプレDNSを置換→§インバウンド＋アウトバウンド§両方'),
 [('オンプレからVPC内のプライベートドメインを解決するには、アウトバウンドエンドポイントを作成する。',False,'オンプレ→VPCは<b class="key">インバウンド</b>エンドポイント。アウトバウンドはVPC→オンプレ。')],
 diagram=H+'rectangle "On-premises" {\n  TraditionalServer(dns, "On-prem DNS\\nexample.internal", "")\n  TraditionalServer(cli, "Office clients", "")\n}\nrectangle "AWS VPC" {\n  Route53(inb, "Resolver Inbound EP", "")\n  Route53(outb, "Resolver Outbound EP\\n+ Forwarding Rule", "")\n  Route53(phz, "Private Hosted Zone\\naws.example.com", "")\n  EC2(ec2, "EC2", "")\n}\ncli --> dns\ndns --> inb : "条件付き転送 aws.example.com\\n(VPN / DX)"\ninb --> phz\nec2 --> outb\noutb --> dns : "example.internal"\n@enduml')
c.page('Resolver転送ルール',
 ul('ルール種別：§転送（FORWARD）§、システム（SYSTEM＝転送しない）、再帰','ドメイン名ごとにターゲットIP（オンプレDNS）を指定。複数ターゲット可','§最も具体的なドメイン§に一致するルールが優先。特定ドメイン以外はデフォルト解決','ルールは§VPCに関連付け§て有効化','§AWS RAM§で他アカウント/組織へ§共有§→関連付けを各VPCで実施')+
 p('PHZとオンプレDNSの両方を解決させたいVPC→アウトバウンド＋転送ルールを共有サービスVPCに置き、各VPCに関連付け。'),
 [('Resolverの転送ルールは、RAMで組織内の他アカウントと共有できる。',True,'<b class="key">AWS RAM</b>で共有し、各アカウントのVPCに関連付ける。')])
c.page('ハイブリッドDNSの設計パターン',
 ul('§集中型§：共有サービスVPCにインバウンド/アウトバウンドEP＋PHZ。各VPC/アカウントにルール共有・PHZ関連付け','段階的移行：各VPCにPHZ、出力VPCにEPと転送ルール','アカウントごとにサブドメイン管理：中央PHZ＋Resolverのイン/アウトバウンド＋転送ルールで集約し、各アカウントとの§ネットワーク到達性§を確保','AWS Managed Microsoft AD：ADのDNSへ§条件付き転送§、またはResolverルール','EFSマウント名：組織全VPCにルールを共有し§オンプレ名＋AWS名§を解決')+
 p('到達性（VPN/DX/TGW/ピアリング）が無いとDNS転送は失敗する。'),
 [('ハイブリッドDNSでは、DNS転送に加えて、エンドポイントとオンプレDNS間のネットワーク到達性が必要である。',True,'Resolverは<b class="key">VPN/DX/TGW等の到達性</b>が前提。')])
c.page('VPCエンドポイントのプライベートDNS',
 ul('インターフェイスEPの§プライベートDNS有効化§→標準名（例 sqs.region.amazonaws.com）がVPC内でEPのプライベートIPに解決','必要条件：VPCの§enableDnsSupport/enableDnsHostnames§','§オンプレ§はVPC内リゾルバーを使えない→§EP固有DNS名（vpce-…）§を使う、または§インバウンドEP＋条件付き転送§で標準名を解決','Secrets Manager等のPrivateLinkとオンプレ名解決を併用：Resolverルールをオンプレ転送用に併設')+
 p('¦ひっかけ¦：オンプレから標準名を引くと§パブリックIP§が返る。'),
 [('オンプレから標準のサービス名（sqs.region.amazonaws.com）を引くと、プライベートDNSによりEPのIPが返る。',False,'プライベートDNSは<b class="key">VPC内のみ</b>有効。オンプレはEP固有名またはインバウンドEP経由で解決する。')])

c.lesson('DNSSECとDNS保護',['DNSSEC','運用'])
c.page('Route 53 DNSSEC署名',
 ul('パブリックホストゾーンの§署名§（応答の改ざん検知）。§PHZは非対応§','§KSK§：お客様管理の§KMS非対称キー（us-east-1、ECC_NIST_P256）§から作成','§ZSK§：Route 53が管理し§自動ローテーション§','KSKローテーションは§お客様の責任§','有効化後、§親ゾーンにDSレコード§を登録して信頼チェーン完成（Route 53登録ドメインはコンソールで追加）')+
 p('ZSK＝AWS管理、KSK＝顧客管理。責任分界が頻出。'),
 [('Route 53のDNSSECでは、ZSKのローテーションは顧客が行う。',False,'ZSKは<b class="key">Route 53が自動ローテーション</b>。KSKのローテーションが顧客責任。')])
c.page('DNSSEC運用と証明書',
 ul('導入手順：KMSキー作成→KSK作成→署名有効化→§親へDS登録§','監視：CloudWatch（us-east-1）の§DNSSECInternalFailure§、§DNSSECKeySigningKeysNeedingAction§メトリクスにアラーム','DS登録前に署名を有効にしすぎるとバリデーション失敗→§TTL短縮・DS登録順序§に注意','DNSSECは§DNSの応答§の真正性。Webサーバーの身元は§パブリックCA署名のX.509証明書（ACM等）§で別途担保','DNS保護：§Resolver DNS Firewall§（ドメイン許可/拒否）、§Resolverクエリログ§')+
 p('DNSSEC＋TLS証明書は§補完関係§で代替ではない。'),
 [('DNSSECを有効にすれば、Webサーバーのサーバー証明書は不要になる。',False,'DNSSECはDNS応答の改ざん防止のみ。サーバー認証・暗号化には<b class="key">TLS証明書</b>が必要。')])

S='Route 53 / DNS'
q(S,'次のうち最も適切なものを1つ選びなさい。','オンプレのアプリがプライベートドメインでVPC内アプリへアクセスする（VPN経由、非公開）。',
 ['PHZを作成し、Resolverインバウンドエンドポイントへ向けてオンプレDNSで条件付き転送する','パブリックホストゾーンにプライベートIPを登録する','アウトバウンドエンドポイントを作成する','EC2にDNSサーバーを構築する'],1,
 'オンプレ→VPCの名前解決はインバウンドEP＋条件付き転送。パブリックゾーンへの登録は情報漏えいリスク。','インバウンド/アウトバウンドエンドポイント')
q(S,'次のうち最も適切なものを1つ選びなさい。','VPC内EC2からオンプレのexample.internalを解決したい。VPNは構築済みで、運用は最小にしたい。',
 ['Resolverアウトバウンドエンドポイントと転送ルールを作成し、VPCに関連付ける','インバウンドエンドポイントを作成する','DHCPオプションセットでオンプレDNSを全て指定する','hostsファイルに記載する'],1,
 'VPC→オンプレはアウトバウンドEPと転送ルール。複数VPCにはRAM共有。','Resolver転送ルール')
q(S,'次のうち最も適切なものを1つ選びなさい。','組織内の多数のアカウントのVPCから、オンプレDNSの名前を解決させたい。',
 ['中央VPCにアウトバウンドEPを作成し、転送ルールをRAMで共有して各VPCに関連付ける','各VPCにアウトバウンドEPを個別作成する','ルールをメールで配布する','全VPCにVPCピアリングを作る'],1,
 'EPを集約し、ルールを共有。各VPCでの関連付けのみで済み運用が最小。','Resolver転送ルール')
q(S,'次のうち最も適切なものを1つ選びなさい。','同一ホスト名を、VPC内ではプライベートIP、インターネットではパブリックIPで返したい。',
 ['同名のPHZをVPCに関連付け、DNS属性を有効化してスプリットホライズンにする','パブリックゾーンのみで運用する','加重ルーティングを使う','CNAMEで切り替える'],1,
 '同名のPHZとパブリックゾーンを使うスプリットホライズン。VPCのDNS属性を有効に。','PHZとスプリットホライズンDNS')
q(S,'次のうち最も適切なものを1つ選びなさい。','本番アカウントのexample.com配下のstg.example.comを、ステージングアカウントで自由に管理させたい。',
 ['ステージングにstg.example.comのホストゾーンを作成し、本番ゾーンにそのNSレコードを追加する','本番にレコードを全て作る','ドメインを別名で登録し直す','ステージングのPHZを作る'],1,
 'NS委任でサブドメインを別アカウントで管理できる。','サブドメイン委任')
q(S,'次のうち最も適切なものを1つ選びなさい。','2リージョンのALBへ、レイテンシー最小で振り分け、障害時は次に近いリージョンにしたい。',
 ['各ALBへレイテンシールーティングのAliasを作り、ターゲットの正常性評価を有効にする','加重ルーティングで50:50にする','位置情報ルーティングにする','単一ALBにする'],1,
 'レイテンシー＋Evaluate Target Healthで自動的に次善リージョンへ。','レイテンシールーティングと複数リージョン')
q(S,'次の記述のうち正しいものを2つ選びなさい。','Route 53のDNSSECについて。',
 ['KSKはお客様管理のKMSキーから作成する','ZSKはお客様がローテーションする','親ゾーンへのDSレコード登録が必要','プライベートホストゾーンにも署名できる','KMSキーは任意のリージョンでよい'],[1,3],
 'KSKはus-east-1のKMS非対称キー。ZSKはAWS自動。DS登録で信頼チェーン完成。PHZ非対応。','Route 53 DNSSEC署名')
q(S,'次のうち最も適切なものを1つ選びなさい。','複数リージョンのVPCのリソースに共通サフィックスaws.example.comを割り当てたい。',
 ['1つのPHZを全VPCに関連付け、全レコードをそこに作成する','リージョンごとに別名のPHZを作る','パブリックゾーンに作る','VPC毎にhostsを管理する'],1,
 'PHZは複数VPC・リージョンに関連付け可能。','マルチVPC・マルチアカウントのPHZ')
q(S,'次のうち最も適切なものを1つ選びなさい。','DNSプロバイダーとレジストラをダウンタイムなしでRoute 53に移行する。',
 ['レコードをRoute 53にコピーしNSを切替え、反映後にドメイン登録を移管する','先に登録を移管する','NS切替え後にレコードを手入力する','TTLを最大にして切替える'],1,
 '解決を維持するため、先にレコードを複製してから段階的に切替える。','DNS/ドメインのRoute 53移行')
q(S,'次のうち最も適切なものを1つ選びなさい。','オンプレからSQSのインターフェイスエンドポイントへ、名前解決を含めて到達させたい。',
 ['EP固有のDNS名を使う、またはインバウンドEPで標準名を解決する','標準名をそのまま引く','パブリックDNSのみ使用','NATを配置する'],1,
 'プライベートDNSはVPC内のみ。オンプレはEP固有名またはインバウンドEP経由で解決。','VPCエンドポイントのプライベートDNS')
