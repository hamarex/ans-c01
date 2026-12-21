from common import *
H='@startuml\n!include <awslib/AWSCommon>\n!include <awslib/NetworkingAndContentDelivery/all.puml>\n!include <awslib/Compute/all.puml>\n!include <awslib/general/all.puml>\nhide stereotype\n'
c=Ch(2,'ハイブリッド接続（Direct Connect / Site-to-Site VPN / Transit Gateway）')
S2='ハイブリッド接続'

# ===== L1 DX基礎
c.lesson('Direct Connect の基本',['接続形態','VIF','冗長性','DXゲートウェイ'])
c.page('接続形態とルーター要件',
 tbl(['種別','速度','特徴'],
  ['§専用接続§','1/10/100Gbps','お客様専用ポート。LAG・MACsec・VIF複数作成可'],
  ['§ホスト接続§','50Mbps〜25Gbps','APNパートナーが提供。§1接続につきVIF1つ§'])+
 h5('オンプレルーター側の最小要件')+
 ul('§シングルモードファイバー§（1Gbps＝1000BASE-LX、10G＝10GBASE-LR）','§802.1Q VLAN§対応','§BGPとBGP MD5認証§（ピアIPを指定したBGPセッション）','自動ネゴシエーション無効・ポート速度/全二重を明示（1Gbpsは例外）')+
 p('¦ひっかけ¦：マルチモードファイバーは非対応。'),
 [('Direct Connectの1Gbps接続ではシングルモードファイバーと802.1Q VLANが必要である。',True,'1000BASE-LXの<b class="key">シングルモードファイバー</b>、802.1Q、MD5付きBGPが必要。')])
c.page('仮想インターフェイス（VIF）の種類',
 tbl(['VIF','到達先','主な用途'],
  ['§プライベートVIF§','VGW／§DXゲートウェイ§経由のVPC','VPCのプライベートIPへ接続'],
  ['§パブリックVIF§','AWSのパブリックエンドポイント（S3等）','パブリックIPのサービス。§VPN over DX§の土台'],
  ['§トランジットVIF§','DXGW経由の§Transit Gateway§','多数VPC・マルチリージョン'])+
 ul('プライベートVIFはVPC（VGW）単位。VPC数が増えると§VIF/VPC上限§に当たる→§TGW＋トランジットVIF§で集約','プライベートVIF＋S3ゲートウェイEPだけでは§オンプレからS3へ届かない§（EPはVPC内のみ）','オンプレ→S3：パブリックVIF、またはプライベートVIF上のインターフェイスEP'),
 [('トランジットVIFは、DXゲートウェイ経由でTransit Gatewayに接続するために使う。',True,'トランジットVIF→<b class="key">DXゲートウェイ→TGW</b>の構成で多数VPCに到達できる。')])
c.page('DXの冗長性設計',
 tbl(['目的','構成'],
  ['最大の耐障害性','§2つ以上のDXロケーション§、各ロケーションに§別ルーター＋別接続§（例：2拠点×2本＝4本）'],
  ['帯域拡大','§LAG§（同一速度・同一ロケーション・最大4本）や複数接続の追加'],
  ['コスト重視のバックアップ','VPNをバックアップに（帯域・遅延は劣る）'])+
 ul('DX接続の障害に備え、拠点ごとに§別ロケーション§の接続を持つ','10Gbps超が必要で最小コスト→拠点ごとに別ロケーションの接続を複数本＋LAG','リモート従業員のVPNトラフィック増でDXが遅い→VPNではなく§DX帯域の増強§（追加接続/LAG）'),
 [('LAGは異なるDXロケーションの接続をまとめて束ねられる。',False,'LAGは<b class="key">同一ロケーション・同一速度</b>の接続のみ。ロケーション冗長は別接続で構成する。')],
 diagram=H+'rectangle "On-premises DC" {\n  TraditionalServer(r1, "Router 1", "")\n  TraditionalServer(r2, "Router 2", "")\n}\nrectangle "DX Location A" {\n  DirectConnect(a, "DX 10G x2 (LAG)", "")\n}\nrectangle "DX Location B" {\n  DirectConnect(b, "DX 10G x2 (LAG)", "")\n}\nrectangle "AWS Region" {\n  rectangle "DX Gateway" as dxgw\n  TransitGateway(tgw, "Transit Gateway", "")\n}\nr1 --> a\nr2 --> b\na --> dxgw : "Transit VIF"\nb --> dxgw : "Transit VIF"\ndxgw --> tgw\n@enduml')
c.page('Direct Connectゲートウェイ（DXGW）',
 ul('DXGWは§グローバル§リソース。複数リージョンのVPC（VGW）／TGWに接続','オンプレ⇔VPC・TGWは可。§VPC間・DXGW越しのDX⇔DX（SiteLink無し）は不可§','TGWとの関連付けは§トランジットVIF§、VGWとは§プライベートVIF§','§Allowed prefixes§：TGW関連付けごとにオンプレへ広報するCIDRを指定（最大§200§）。集約CIDRで枠を節約','§クロスアカウント§：TGW所有者が関連付け提案→DXGW所有者が承認')+
 p('例：買収先B社のTGWをA社のDXGWに繋ぐ→B社が§関連付け提案§を作成、A社が承認。'),
 [('DXGWにTGWを関連付ける場合、Allowed prefixesでオンプレへ広報するルートを制御する。',True,'TGW関連付けの<b class="key">Allowed prefixes</b>に指定したCIDRがオンプレへ広報される。')],
 diagram=H+'TraditionalServer(op, "On-premises", "")\nDirectConnect(dx, "Direct Connect", "")\nrectangle "DX Gateway (global)" as dxgw\nrectangle "us-east-1" {\n  TransitGateway(tgw1, "TGW", "")\n  EC2(v1, "VPCs", "")\n}\nrectangle "eu-west-1" {\n  TransitGateway(tgw2, "TGW", "")\n  EC2(v2, "VPCs", "")\n}\nop --> dx\ndx --> dxgw : "Transit VIF"\ndxgw --> tgw1\ndxgw --> tgw2\ntgw1 --> v1\ntgw2 --> v2\ntgw1 <..> tgw2 : "TGW Peering"\n@enduml')

# ===== L2 DX経路制御
c.lesson('Direct Connect の経路制御とフェイルオーバー',['BGP優先度','BFD','経路広報制限','マルチリージョン'])
c.page('BGP経路選択（AWS→オンプレ方向）',
 p('AWSは次の順で経路を選択する。')+
 ul('①§最長プレフィックス一致§（/24 は /16 より優先）','②§ローカルプリファレンス§（BGPコミュニティで指定）','③§AS_PATH§（短い方）')+
 tbl(['コミュニティ','意味'],['7224:7300','§高§優先（プライマリ）'],['7224:7200','中'],['7224:7100','§低§優先（セカンダリ）'])+
 ul('AS_PATHプリペンドは②が同値のとき有効。複数経路で§同一プレフィックス§のとき、劣後側にプリペンド','オンプレ→AWS方向はお客様ルーターの§ローカルプリファレンス§で制御（例：2本目はフェイルオーバー専用→2本目側のLPを下げる）'),
 [('同一DXGWに/16と/24を別VIFがアドバタイズした場合、/24宛のトラフィックは/24をアドバタイズしたVIFへ向かう。',True,'<b class="key">最長一致</b>はAS_PATHやLPより優先される。')])
c.page('BFDによる高速フェイルオーバー',
 ul('BGPのデフォルトHold timeは§90秒§→障害検知に最大約90秒','BGPタイマー調整は限界あり→§BFD§を使う','AWS側（DXエンドポイント）は§BFD応答対応済み§。お客様ルーターで§BFDを有効化§すれば、検知が§秒単位（1秒未満）§に短縮','プライベート/トランジット/パブリックVIFのBGPピアで利用可')+
 p('¦ひっかけ¦：「BGPキープアライブ短縮」よりBFDが正解になりやすい。AWS側設定不要。'),
 [('DXのBGPフェイルオーバーが遅い場合、オンプレルーターでBFDを有効化する。',True,'AWS側は対応済み。ルーターで<b class="key">BFD</b>を有効にすれば秒単位で障害検知できる。')])
c.page('BGP広報数の上限と経路集約',
 ul('お客様→AWS：プライベート/トランジットVIFは§100経路§まで。超過で§BGPセッションが切断§','対処：オンプレルーターで§経路を集約（サマライズ）§して広報数を減らす','AWS→オンプレ（DXGW/TGW）：§Allowed prefixes§で広報CIDRを指定。枠が足りない場合は§集約CIDR§を使う','パブリックVIFは自社所有パブリックプレフィックスを広報')+
 p('集約は運用負荷が最小で、ルート追加のたびに設定変更せずに済む。'),
 [('DXのBGP経路数が上限を超えた場合、オンプレルーターでルート集約をして広報数を減らす。',True,'上限（100経路）超過でセッションが落ちるため、<b class="key">集約</b>で広告数を減らす。')])
c.page('マルチリージョンでの経路設計',
 ul('各リージョンのVPC固有CIDRは§そのリージョン側からのみ§広報','加えて全体の§集約CIDR§も広報→リージョン障害時、集約経路で別リージョン経由に迂回（最長一致の性質）','2リージョンTGW間は§TGWピアリング§（静的ルート）で相互到達','トランジットVIF×DXGW×リージョン別TGW関連付けで§1本のDXから全リージョン§に到達')+
 p('集約プレフィックスを使う変更でも、トラフィックの経路目標（優先リージョン）は変えない。'),
 [('TGWピアリングでは、動的ルート伝播によりピア先のルートが自動で学習される。',False,'TGWピアリングは<b class="key">静的ルートのみ</b>。両TGWのRTに対向CIDRの静的ルートを追加する。')])

# ===== L3 暗号化/SiteLink/移行
c.lesson('DXの暗号化・SiteLink・移行',['MACsec','VPN over DX','SiteLink','移行'])
c.page('MACsec（レイヤー2暗号化）',
 ul('DX接続区間（ルーター⇔AWSデバイス）を§レイヤー2§で暗号化。帯域に影響しない','対象：§専用接続§の§MACsec対応ポート§（10G/100G）。ホスト接続は対象外','手順：①MACsec対応接続を作成→②§CKN/CAK§ペアを作成し接続に関連付け→③暗号化モード（should_encrypt／must_encrypt）設定→④§オンプレルーターに同じキー§を設定','LAGでも利用可','鍵漏えい疑い→§新しいCKN/CAK§を作成・関連付けしてキー入れ替え')+
 p('既存接続がMACsec対応かは接続情報で確認。非対応なら対応ポートで新規接続を作る。'),
 [('MACsecはホスト接続でも利用できる。',False,'MACsecは<b class="key">専用接続のMACsec対応ポート</b>のみ。')])
c.page('VPN over DX（IPsec暗号化）',
 tbl(['構成','VIF','VPN終端','特徴'],
  ['パブリックVIF上のVPN','§パブリックVIF§','VGW/TGWのパブリックIP','ホスト接続でも可。DX専用帯域＋IPsec'],
  ['Private IP VPN','§トランジットVIF§','§TGW§（プライベートIP）','パブリックIP不要。TGWにプライベートCIDRを割当て'])+
 ul('全パケット暗号化必須で拠点ごとにDX→各DXにパブリックVIF＋Site-to-Site VPN','インターネット不可＋転送時暗号化：トランジットVIF上のPrivate IP VPN→TGW→VPCのS3§インターフェイスEP§','APNパートナー経由で専用帯域＋暗号化→ホスト接続＋パブリックVIF＋VPN'),
 [('Private IP VPNは、トランジットVIF上でTGWを終端として構成する。',True,'パブリックIPを使わず、<b class="key">トランジットVIF＋TGW</b>でIPsecを張る。')],
 diagram=H+'TraditionalServer(op, "On-prem CGW", "")\nDirectConnect(dx, "Direct Connect", "")\nrectangle "DX Gateway" as dxgw\nTransitGateway(tgw, "Transit Gateway", "")\nEC2(vpc, "VPC (S3 Interface EP)", "")\nop --> dx : "Transit VIF"\ndx --> dxgw\ndxgw --> tgw\nop <..> tgw : "Private IP VPN (IPsec)"\ntgw --> vpc\n@enduml')
c.page('Direct Connect SiteLink',
 ul('DX拠点間（オンプレDC⇔DC）を§AWSグローバルバックボーン§経由で直接接続','§プライベートVIFまたはトランジットVIF§で有効化（DXGW必須）','AWSリージョンを経由せず最短経路。専用回線の§迂回路§としても利用可','買収先のDXと既存DXの接続→§既存DXGWに新VIFを関連付けSiteLink有効化§が最小運用')+
 p('既存VIFで有効化するだけ。追加機器は不要。'),
 [('SiteLinkを有効にすると、DX拠点間の通信もAWSリージョンを経由する。',False,'SiteLinkは<b class="key">リージョンを経由せず</b>AWSバックボーンで拠点間を直接接続する。')])
c.page('DXの移行・バックアップ設計',
 ul('DCを移転（例：バージニア→NY）：§新ホスト接続＋新プライベートVIFを既存DXGWへ接続§、BGPで§バックアップ経路§（LP低/プリペンド）にして検証後に切替え→ダウンタイム最小','DX開通待ち：§TGW＋複数VPN（ECMP）§で暫定帯域確保','2リージョンVPC×800Mbps：DX＋DXGW＋プライベートVIFで複数VPCに接続','プライベートVIFは§VIF上限§があるため、数が多ければTGW＋トランジットVIFへ')+
 p('構成変更時は§まず新経路を低優先で並行稼働§させ、切替え後に旧経路を撤去する。'))

# ===== L4 VPN
c.lesson('Site-to-Site VPN',['VPN基本','DPD','ECMP','Accelerated VPN','証明書認証'])
c.page('Site-to-Site VPNの基本',
 tbl(['項目','内容'],
  ['構成要素','§VGW or TGW§（AWS側）、§カスタマーゲートウェイ（CGW）§（オンプレ側）'],
  ['トンネル','1接続＝§2本§（別AZ）。1本あたり最大§1.25Gbps§'],
  ['ルーティング','§動的（BGP）§または静的'],
  ['IKE','IKEv1/§IKEv2§、IPsec'],
  ['VGW終端','VPC1つ専用。ECMP非対応'],
  ['TGW終端','複数VPC、§ECMP§、§アクセラレーション§が可能'])+
 ul('CGWは冗長のため§複数台・複数ISP§で別VPNを作成','BGPなら§VPC CIDR追加時も自動追随§（TGWはVPCアタッチメントからVPNのRTへ伝播有効化）','静的ルートは拠点サブネット追加のたびに更新が必要→§BGPへ変更§で運用削減'),
 [('Site-to-Site VPNの1トンネルの最大帯域はおよそ1.25Gbpsである。',True,'1トンネル<b class="key">1.25Gbps</b>上限。帯域拡大はTGWの§ECMP§で複数トンネルを束ねる。')],
 diagram=H+'TraditionalServer(cgw1, "CGW 1 (ISP-A)", "")\nTraditionalServer(cgw2, "CGW 2 (ISP-B)", "")\nTransitGateway(tgw, "Transit Gateway", "")\nEC2(vpc, "VPCs", "")\ncgw1 --> tgw : "VPN-1 (2 tunnels)"\ncgw2 --> tgw : "VPN-2 (2 tunnels)"\ntgw --> vpc\n@enduml')
c.page('DPD・再確立・監視',
 ul('§DPD§（Dead Peer Detection）：タイムアウト時のアクション＝clear（既定）/none/§restart§','断続切断でIKEセッションが落ちる→DPDタイムアウトアクションを§restart§に設定し再確立','スタートアクション：§start§ならAWS側から確立を開始、add ならオンプレ側からのトラフィックで確立','監視：CloudWatch §TunnelState§（1=UP、0=DOWN）。VPN単位では0.5が片トンネルUP','単一CGW・単一ISPのVPN断を検知→各VPNに§TunnelState&lt;1のアラーム§＋第2CGW/ISPのVPN')+
 p('通知漏れ防止には§アラーム→SNS§を必ず設定。'),
 [('TunnelStateが1未満になるアラームを設定すると、片方のトンネル断も検知できる。',True,'TunnelStateはUP=1。片側ダウンで<b class="key">1未満</b>になるためアラーム化できる。')])
c.page('ECMPと帯域拡大',
 ul('§TGW§の同一宛先に複数VPNトンネル→§ECMP§で負荷分散（合計最大約50Gbps）','要件：VPNアタッチメントで§ECMPサポート有効§、§BGP（動的ルーティング）§、AS_PATH長・プレフィックスが§同一§','静的ルートのVPNは§ECMP不可§','往復が別トンネルを通ると§オンプレのステートフルFWでドロップ§→CGW側のトンネル選択設計も揃える','VPN遅延短縮・帯域拡大：TGWでECMP＋DXなど§高帯域経路の追加§')+
 p('VGW終端のVPNはECMP非対応（1接続の2トンネルはアクティブ/スタンバイ）。'),
 [('TGWのECMPは静的ルーティングのVPNでも利用できる。',False,'ECMPは<b class="key">BGP動的ルーティング</b>が前提。静的ルートでは利用できない。')],
 diagram=H+'TraditionalServer(cgw, "CGW", "")\nTransitGateway(tgw, "Transit Gateway (ECMP有効)", "")\nEC2(vpc, "VPCs", "")\ncgw --> tgw : "VPN1 tunnel 1.25G"\ncgw --> tgw : "VPN1 tunnel 1.25G"\ncgw --> tgw : "VPN2 tunnel 1.25G"\ncgw --> tgw : "VPN2 tunnel 1.25G"\ntgw --> vpc\n@enduml')
c.page('アクセラレーテッドSite-to-Site VPN',
 ul('§AWS Global Accelerator§のエッジ経由で最寄りのエッジからAWSバックボーンに入る→インターネット経路より§低遅延・安定§','対象は§TGW終端のVPNのみ§（VGW不可）','§作成時にのみ§有効化可。既存VPNは後から切替不可→§新規VPNを作成§して移行','大陸間（アジアDC→us-east-1等）や混雑回避に有効','複数アカウントのVPC：TGWを§RAMで共有§し、アクセラレーテッドVPN')+
 p('¦ひっかけ¦：VGWの既存VPNでアクセラレーションを後付け有効化は不可。'),
 [('既存のVGW終端VPNに、後からアクセラレーションを有効化できる。',False,'アクセラレーションは<b class="key">TGW終端の新規VPN</b>作成時のみ設定できる。')])
c.page('証明書認証とプライベートVPN',
 ul('事前共有鍵（PSK）の代わりに§ACM Private CA§発行の§証明書§でCGWを認証できる','証明書認証は§IKEv2§で利用','オンプレに§固定パブリックIPがない§場合の確立に有効（証明書でCGWを識別）','EC2をオンプレ拡張として使い通信を全てオンプレFW経由に：サーバーは§プライベートサブネット§、VPNで§オンプレへデフォルトルート§を向ける')+
 p('Private IP VPNは§DXのトランジットVIF§が前提（前ページ参照）。'),
 [('証明書ベースのVPN認証には、ACM Private CAで発行した証明書とIKEv2を使う。',True,'証明書認証は<b class="key">IKEv2</b>で、ACM Private CAの証明書を使う。')])

# ===== L5 TGW
c.lesson('Transit Gateway',['基本','ルートテーブル','分離設計','ピアリング','DX連携'])
c.page('Transit Gatewayの基本',
 ul('リージョン内の§ハブ&スポーク§型ルーター','アタッチメント種別：§VPC／VPN／DXGW／ピアリング／Connect／マルチキャスト§','アタッチメントごとに§AZのサブネット§（ENI）を指定。推奨は§専用/28サブネット§','§RAM§で他アカウント/組織に共有','リージョン間は§ピアリング§、MTUは§8500§','ASNを指定（既定64512）。ピアリング・VPN・DXGWで利用')+
 p('VPCピアリング比：§推移的ルーティング可・集中管理§、データ処理料金あり。'),
 [('TGWは複数アカウントにRAMで共有できる。',True,'<b class="key">AWS RAM</b>でTGWを共有し、他アカウントのVPCをアタッチできる。')])
c.page('TGWルートテーブル（関連付けと伝播）',
 tbl(['操作','意味','数'],
  ['§関連付け（association）§','アタッチメントからのトラフィックが§どのRTを参照するか§','1アタッチメント：§1つ§'],
  ['§伝播（propagation）§','アタッチメントのCIDRを§RTに自動登録§','複数RTへ可'])+
 ul('既定RTを使うと全員が通信可。§分離§するにはRTを分ける','VPCルート追加後もVPNを維持：VPCアタッチメントから§VPNのRT§へ伝播を有効化すれば自動追随','静的ルートは伝播より優先。§blackhole§ルートで遮断可','最長一致→静的→伝播（VPC＞DXGW＞VPN等）の順'),
 [('TGWの1つのアタッチメントは、複数のTGWルートテーブルに関連付けできる。',False,'関連付けは<b class="key">1アタッチメント＝1RT</b>。伝播は複数RTへ可能。')])
c.page('TGWによる分離設計',
 ul('パターン1：§共有サービスVPC§型。本番/非本番は共有サービスとのみ通信し、相互は遮断','設定：本番・非本番アタッチメント用RT→§共有サービスのルートのみ伝播§、共有サービス用RT→§本番・非本番両方を伝播§','BU分離：BUごとにRTを作り関連付け・伝播を制御。リージョン追加時も同パターンで拡張','開発/本番をオンプレと接続：単一TGWでRTを分け、§DXGW（トランジットVIF）§のアタッチメントを関連付け','TGW間はRT設計を各リージョンで揃える')+
 p('「VPC同士は分離、共有サービス/オンプレとのみ通信」＝VPCごとの専用RT＋共有用RT。'),
 [('TGWで本番と非本番を分離するには、各アタッチメントのRTに相手側のルートを伝播しない。',True,'<b class="key">伝播するルートを制限</b>して到達性を制御する。')],
 diagram=H+'rectangle "Prod VPC" as prod\nrectangle "Dev VPC" as dev\nrectangle "Shared Services VPC" as shared\nTransitGateway(tgw, "Transit Gateway", "")\nnote right of tgw\n  RT-Spoke: 伝播=Sharedのみ\n  RT-Shared: 伝播=Prod,Dev\nend note\nprod --> tgw\ndev --> tgw\nshared --> tgw\n@enduml')
c.page('TGWピアリング',
 ul('リージョン間（同一リージョンも可）TGW同士を接続。AWSバックボーンで§暗号化§','§静的ルートのみ§（動的伝播なし）。両TGWのRTに対向CIDRを登録','クロスアカウント可：ピアリングアタッチメントを作成→相手が§承認§','VPCルートテーブルにも§対向CIDR→TGW§を追加','リージョン間VPC接続で帯域最大・遅延最小・運用最小→§TGWピアリング§','新リージョン追加：新TGWを作り既存TGWとピアリング、静的ルート相互登録')+
 p('2リージョンVPC＋オンプレ接続のコスト効率：各リージョンTGW＋ピアリング＋オンプレはVPN。'),
 [('別リージョンのVPC間通信にTGWピアリングを使う場合、VPCのルートテーブルにも対向CIDR宛てルートが必要である。',True,'TGWのRTだけでなく、<b class="key">VPC側RT</b>にも対向CIDR→TGWを追加する。')])
c.page('TGW＋Direct Connectの標準パターン',
 ul('標準：§TGWにVPC接続→DXGWとTGW関連付け→各DCからトランジットVIF§（運用最小）','複数リージョン：DXGWに各TGWを関連付け＋TGWピアリング→§1本のDXで全リージョン§','DXGWへTGW関連付けは§1つのDXGWに最大3つのTGW§','VPC・VIF上限を超える拡張→TGW集約','3リージョン30VPC＋集中FW：TGW＋§検査VPC§＋DX冗長で構成')+
 p('DXGWに別アカウントのTGWを追加：TGW側が§関連付け提案§。'),
 [('1本のDXで複数リージョンのVPCに到達するには、トランジットVIFをDXGWに作成し、各リージョンのTGWを関連付ける。',True,'<b class="key">DXGW＋トランジットVIF</b>で各リージョンのTGWに到達できる。')])

# ===== L6 TGW応用
c.lesson('TGWの応用（検査・Connect・マルチキャスト）',['検査','Connect','マルチキャスト'])
c.page('TGWによる集中検査',
 ul('検査VPC（Network Firewall／GWLB＋サードパーティ）をTGWに接続し、スポークVPCのトラフィックを経由させる','スポークRT：§デフォルトルート→検査アタッチメント§。検査RT：全スポークへ伝播','検査VPCアタッチメントは§アプライアンスモード§有効（対称ルーティング）','検査VPC内：TGW用サブネット→FW/GWLBエンドポイント→（インターネットならNAT/IGW）','リージョン間：送信元リージョンの検査VPCで検査→§TGWピアリングは静的ルート必須§で検査経由を指定')+
 p('GWLB構成：検査VPCに§GWLB＋GWLBエンドポイント§、プロトコルはGENEVE。'),
 [('リージョン間トラフィックを検査VPC経由にするには、TGWピアリングの静的ルートで検査アタッチメントを経由するよう設計する。',True,'ピアリングは<b class="key">静的ルート</b>のみ。検査経由となるよう各TGWのRTを設定する。')])
c.page('Transit Gateway Connect（SD-WAN統合）',
 ul('サードパーティSD-WAN仮想アプライアンスとTGWを§GREトンネル§で接続','§トランスポート§はVPCまたはDXのアタッチメント','§BGP§でルート交換。1GREトンネル最大§5Gbps§、Connectアタッチメントあたり最大4ピア＝§最大20Gbps§','IPsec VPNのトンネル上限（1.25Gbps）超過→Connectで解決','アプライアンスの冗長・待機系：§BGPのルート優先度（AS_PATH等）§で制御','MPLS/VRF移行：ルーターのVRFごとにConnectピア/セグメントを対応')+
 p('SD-WAN＋VPN多数接続による帯域・ルート数・コスト課題→TGW Connectでネイティブ統合。'),
 [('SD-WANアプライアンスから5Gbps以上を得るには、IPsec VPNよりTGW ConnectのGREが適する。',True,'VPNは1トンネル1.25Gbps。<b class="key">Connect（GRE）</b>は1トンネル5Gbpsまで。')],
 diagram=H+'rectangle "VPC (SD-WAN Hub)" {\n  EC2(sdwan, "SD-WAN virtual appliance", "")\n}\nTransitGateway(tgw, "Transit Gateway", "")\nrectangle "Other VPCs" as other\nsdwan --> tgw : "Connect (GRE + BGP)\\nTransport=VPC attachment"\ntgw --> other\n@enduml')
c.page('TGWマルチキャスト',
 ul('TGWが§マルチキャストルーター§として動作（VPC内ではなくTGW経由）','§マルチキャストドメイン§を作成し、VPCアタッチメント/サブネットを§関連付け§','グループメンバー登録：§静的§ または §IGMPv2による動的登録§','動的受信（複数VPC）→IGMPv2ドメイン。ホストは§Nitro系インスタンス§','マルチキャストはUDP、送信元/受信者をグループ設定')+
 p('5VPCに動的受信者→§IGMPをサポートするドメイン§を作成し各VPCサブネットを関連付け。'),
 [('TGWマルチキャストでは、IGMPv2により受信者が動的にグループ参加できる。',True,'<b class="key">IGMPv2</b>で動的にメンバー登録できる（静的も可）。')])

# ===== L7 Cloud WAN / Client VPN
c.lesson('AWS Cloud WAN と Client VPN',['Cloud WAN','Client VPN'])
c.page('AWS Cloud WANの概念',
 tbl(['要素','役割'],
  ['§コアネットワーク§','グローバルWAN。§コアネットワークポリシー（JSON）§で定義'],
  ['§コアネットワークエッジ§','リージョンごとのルーティング拠点'],
  ['§セグメント§','ルーティング分離ドメイン（BU/環境）。既定で§セグメント間は隔離§'],
  ['アタッチメント','VPC/VPN/Connect/TGW RT など'])+
 ul('BU単位でVPCを分離しマルチリージョン拡張→セグメントにVPCアタッチメントを紐付け','リージョン追加もポリシーで§エッジ追加§'),
 [('Cloud WANのセグメント間は、既定では相互通信できない。',True,'セグメントは<b class="key">既定で隔離</b>。通信させるにはポリシーで共有/静的ルートを設定する。')],
 diagram=H+'rectangle "Core Network (Policy)" {\n  rectangle "Segment: prod" as prod\n  rectangle "Segment: dev" as dev\n  rectangle "Segment: inspection" as insp\n}\nrectangle "Edge us-east-1" as e1\nrectangle "Edge ap-northeast-1" as e2\nEC2(v1, "VPC (prod)", "")\nEC2(v2, "VPC (dev)", "")\nv1 --> prod\nv2 --> dev\nprod -[hidden]- dev\ne1 -- e2 : "AWS backbone"\n@enduml')
c.page('Cloud WANポリシー設計',
 ul('§アタッチメントポリシー§：ルール番号順に評価。§タグ（env=prod等）§で自動的にセグメントへ関連付け','本番だけ§承認必須§（require-attachment-acceptance）→本番向けルールに指定し、他ルールは不要','セグメント同士の通信：§segment-actions の share§（ルート共有）、または相手CIDR向け§静的ルート§（アタッチメント指定）','§isolate-attachments§：同一セグメント内のアタッチメント同士を隔離','インターネット向けを検査：検査用セグメントと共有＋§静的デフォルトルート§')+
 p('新BUのVPCは相互不可、インターネットは検査経由＝BUセグメントでisolate＋検査セグメントと共有。'),
 [('isolate-attachmentsを有効にすると、同一セグメント内のVPC同士も通信できなくなる。',True,'<b class="key">isolate-attachments</b>で同一セグメント内も隔離される。')])
c.page('AWS Client VPN',
 ul('リモートユーザー向けのマネージドVPN（OpenVPN）','構成要素：§クライアントVPNエンドポイント§、§ターゲットネットワーク関連付け（サブネット）§、§認可ルール§、§ルート§','認証：§Active Directory／相互証明書／SAML§','§スプリットトンネル§有効：VPC/オンプレ宛のみVPN経由。それ以外は端末のインターネットを直接利用','追加の到達先：ルート追加＋§認可ルール§＋SG許可が必要','§VPCピアリング§先へも、ルートと認可ルールを追加すれば到達可（別リージョンも）')+
 p('フルトンネルだと位置情報サービス等の結果が不正確→スプリットトンネルで解消。'),
 [('Client VPNでスプリットトンネルを有効にすると、VPN宛以外の通信は端末側から直接インターネットに出る。',True,'<b class="key">スプリットトンネル</b>では指定ルートのみVPN経由となる。')])

# ===== chapter end
q=c.q
q('DX','次のうち最も適切なものを1つ選びなさい。','DX接続のBGPフェイルオーバーに約90秒かかる。最も効果的な改善策は。',
 ['オンプレルーターでBFDを有効化する','BGPキープアライブを無制限に延長する','VPNを並列に追加する','プライベートVIFをパブリックVIFへ変更する'],1,
 'BGPのHold timeが90秒のため検知が遅い。AWS側はBFD対応済みで、ルーターでBFDを有効化すれば秒単位で検知できる。','BFDによる高速フェイルオーバー')
q('DX','次のうち最も適切なものを1つ選びなさい。','1本のDXで、us-east-1のTGW接続VPC群とeu-west-1のTGW接続VPC群に到達させたい。',
 ['DXGWにトランジットVIFを作成し、両リージョンのTGWを関連付ける','リージョンごとにDXを追加する','VPCごとにプライベートVIFを作る','パブリックVIF上でVPNを張る'],1,
 'DXGWはグローバルで、複数リージョンのTGWを関連付けられる。トランジットVIFで各TGWに到達できる。','Direct Connectゲートウェイ（DXGW）')
q('DX','次のうち最も適切なものを1つ選びなさい。','同一DXGWに対し、VIF1が10.0.0.0/16、VIF2が10.0.1.0/24をアドバタイズしている。10.0.1.10宛の通信はどちらを使うか。',
 ['VIF2（最長一致）','VIF1（AS_PATHが短いため）','両VIFでECMP','ローカルプリファレンスが高い方'],1,
 'BGPは最長プレフィックス一致が最優先。/24を広報するVIF2が選ばれる。','BGP経路選択（AWS→オンプレ方向）')
q('DX','次の記述のうち正しいものを2つ選びなさい。','Direct ConnectのMACsecについて。',
 ['MACsec対応ポートの専用接続で利用できる','ホスト接続でも利用できる','CKN/CAKを接続に関連付け、ルーターにも同じキーを設定する','AWS側のみ設定すればよい','暗号化により帯域が半減する'],[1,3],
 'MACsecは専用接続のMACsec対応ポート。CKN/CAKをAWS側とルーター側の双方に設定する。帯域への影響は小さい。','MACsec（レイヤー2暗号化）')
q('DX','次のうち最も適切なものを1つ選びなさい。','インターネットを使わず、DX経由でS3へ財務データを送る。転送時の暗号化が必須。',
 ['トランジットVIF上のPrivate IP VPNでTGWへ接続し、VPCのS3インターフェイスエンドポイントへ送る','プライベートVIFとS3ゲートウェイEPのみ','パブリックVIFのみ','インターネットVPN'],1,
 'ゲートウェイEPはVPC外から使えない。IPsecで暗号化しTGW経由でインターフェイスEPへ到達させる。','VPN over DX（IPsec暗号化）')
q('DX','次のうち最も適切なものを1つ選びなさい。','米国と欧州の拠点DCを、既存DXGWに関連付けたVIFで直接接続したい。運用負荷を最小にする方法は。',
 ['既存VIFでSiteLinkを有効化する','拠点間にVPNを張る','TGWピアリングを設定する','新規専用線を調達する'],1,
 'SiteLinkはDX拠点間をAWSバックボーン経由で直接接続し、既存のプライベート/トランジットVIFで有効化できる。','Direct Connect SiteLink')
q('VPN','次のうち最も適切なものを1つ選びなさい。','TGWに接続したVPNが1.25Gbpsの上限に達した。VPN構成のまま帯域を増やしたい。',
 ['BGPの複数VPN接続を作成しTGWのECMPで束ねる','静的ルートのVPNを追加する','VGW終端のVPNに変更する','MTUを大きくする'],1,
 'TGWはBGP動的ルートのVPNトンネルをECMPで束ねられる。静的ルートとVGWはECMP不可。','ECMPと帯域拡大')
q('VPN','次のうち最も適切なものを1つ選びなさい。','アジアのDCからus-east-1へ、低遅延かつ暗号化で最短期間に接続したい。',
 ['TGW終端のアクセラレーテッドSite-to-Site VPNを新規作成する','既存VGW VPNでアクセラレーションを有効化する','DXを新設する','VPCピアリングを使う'],1,
 'アクセラレーションはTGW終端の新規VPNで利用でき、Global Acceleratorのバックボーンで遅延を改善する。DX新設は期間が長い。','アクセラレーテッドSite-to-Site VPN')
q('TGW','次のうち最も適切なものを1つ選びなさい。','本番VPCと非本番VPCは共有サービスVPCとだけ通信させ、本番⇔非本番は遮断したい。',
 ['本番/非本番用RTには共有サービスのルートのみ伝播し、共有サービス用RTには両方を伝播する','全アタッチメントを既定RTに関連付ける','VPCピアリングを使う','全VPCで同じRTを共有する'],1,
 'RTを分けて伝播を制御する。既定RTのままでは相互通信が可能になる。','TGWによる分離設計')
q('Cloud WAN','次のうち最も適切なものを1つ選びなさい。','Cloud WANで別セグメント上のVPC同士を通信させたい。',
 ['ポリシーで各セグメントに相手CIDR向けの静的ルートをアタッチメント指定で追加する','VPCピアリングを作成する','何もしなくても通信できる','セグメントを削除する'],1,
 'セグメント間は既定で隔離されるため、ポリシーでの共有や静的ルート追加が必要。','Cloud WANポリシー設計')
