from b_lib import *
c=Chap(4,'ELB・CloudFront・Global Accelerator')

# ---------- L1 ALB
l=c.lesson('Application Load Balancer',['ELBの種類','ルーティング','TLS','クライアントIP・gRPC・mTLS','スティッキー・スロースタート','コンテナ連携'])
c.page(l,'ELBの4種類と選び方',
P('Elastic Load Balancing は4種類。試験では「どの層で何を見たいか」で選ぶ。')+
T(['種類','層','対象プロトコル','主な用途'],
 ['<b>ALB</b>','L7','HTTP/HTTPS/gRPC/WebSocket','[[パス・ホスト・ヘッダー]]で振り分け、WAF連携'],
 ['<b>NLB</b>','L4','TCP/UDP/TLS','超低遅延、[[静的IP]]、TLSパススルー'],
 ['<b>GWLB</b>','L3','IP(GENEVE)','サードパーティ[[アプライアンス]]の透過検査'],
 ['CLB','L4/L7','旧世代','新規では使わない'])+
UL('ALB/NLB/GWLBはいずれも複数AZに分散して配置する','ロードバランサー自身がVPC内にノード(ENI)を持つ','PrivateLink(エンドポイントサービス)の前段にできるのはNLBとGWLB'),
 ox=[('UDPトラフィックを分散するには、ALBを選ぶ。',False,'ALBはHTTP/HTTPS系(L7)のみ。UDPは<b class="key">NLB</b>(またはGWLB/Global Accelerator)で扱う。'),
     ('サードパーティ製ファイアウォールへ透過的に通信を流すにはGWLBを使う。',True,'GWLBはL3で<b class="key">アプライアンス</b>へ透過転送する専用ELB。')])
c.page(l,'ALBのリスナーとルール',
P('ALBは「リスナー → ルール → ターゲットグループ」の構造。')+
H('ルール条件とアクション')+
T(['項目','内容'],
 ['条件','[[パス]]、ホスト名、HTTPヘッダー、クエリ文字列、HTTPメソッド、[[送信元IP]]'],
 ['アクション','転送(重み付き複数TGも可)、リダイレクト、固定レスポンス、OIDC/Cognito認証'],
 ['ターゲット種別','インスタンス、[[IP]](オンプレ・ピアリング先)、Lambda'])+
UL('IPターゲットは Direct Connect/VPN 越しのオンプレサーバーも登録できる(RFC1918等のIPのみ)','同一URLでも「/management 以下は社内IPのみ管理TGへ」のように[[パス＋送信元IP]]条件を組み合わせられる','新旧クライアントを1つのALBで新旧バックエンドへ分けるのもルール設計で実現する'),
 ox=[('ALBのリスナールールでは、パスと送信元IPを組み合わせた条件を設定できる。',True,'ルールは複数条件のANDで評価でき、<b class="key">送信元IP</b>(source-ip)条件も使える。'),
     ('ALBのターゲットグループにオンプレミスのIPアドレスは登録できない。',False,'ターゲット種別<b class="key">IP</b>を選べば、DX/VPN経由で到達できるオンプレのサーバーを登録できる。')],
 diagram=D('''
!include <awslib/General/Users>
!include <awslib/NetworkingContentDelivery/ElasticLoadBalancingApplicationLoadBalancer>
!include <awslib/Compute/EC2Instance>
left to right direction
Users(u,"クライアント","")
ElasticLoadBalancingApplicationLoadBalancer(alb,"ALB","HTTPS:443")
EC2Instance(web,"Web TG","既定ルール")
EC2Instance(api,"API TG","/api/*")
EC2Instance(adm,"管理TG","/management/* かつ 社内IP")
u --> alb : HTTPS
alb --> web : forward
alb --> api : パス条件
alb --> adm : パス＋送信元IP条件'''))
c.page(l,'ALBのHTTPS終端と証明書',
UL('HTTPSリスナーに[[ACM/IAMの証明書]]を設定し、ALBでTLSをオフロードする','複数ドメインは1リスナーに複数証明書を載せ、[[SNI]]で自動選択','ECC証明書(ECDSA)もALBで利用可能','ターゲットへ再暗号化するにはTGのプロトコルをHTTPSにする(ターゲット証明書は検証されない)','HTTPリスナーは HTTPS へのリダイレクトアクションで統一する')+
H('セキュリティポリシー')+
T(['ポリシー例','特徴'],
 ['ELBSecurityPolicy-TLS13-1-2-*','TLS1.3/1.2、現行の推奨'],
 ['ELBSecurityPolicy-[[FS]]-1-2-*','[[Forward Secrecy]]対応の暗号スイートのみ(セッション毎の一時鍵)'])+
P('「セッションごとに一意の鍵で過去の通信も守る」要件は、リスナーの<b>セキュリティポリシーをFS対応へ変更</b>する。'),
 ox=[('ALBのリスナーは1つの証明書しか設定できない。',False,'追加証明書を登録でき、<b class="key">SNI</b>でホスト名に合う証明書が選ばれる。'),
     ('Forward Secrecyを満たすには、ALBのセキュリティポリシーをFS対応のものにする。',True,'<b class="key">Forward Secrecy</b>対応ポリシーは一時鍵を使う暗号スイートに限定する。')])
c.page(l,'クライアントIP・mTLS・gRPC',
H('クライアントIPの把握')+
UL('ALBはプロキシのため、ターゲットが見る送信元はALBのIP','実IPは[[X-Forwarded-For]]ヘッダー(ほかにX-Forwarded-Proto/Port)で受け取る','Webサーバー側(Apache/nginx等)でこのヘッダーをログ・ACLに使う')+
H('相互TLS(mTLS)とgRPC')+
T(['モード','動作'],
 ['off','クライアント証明書を要求しない'],
 ['[[verify]]','トラストストアでクライアント証明書をALBが検証'],
 ['passthrough','証明書をそのままヘッダーでターゲットへ渡す'])+
UL('ALBは[[gRPC]](HTTP/2、TGのプロトコルバージョンをgRPC)に対応','クライアント〜バックエンドで{{ひっかけ}}：ALB経由のmTLSはALBで終端されるため、真のエンドツーエンドmTLSが必要ならNLBのTCPパススルー'),
 ox=[('ALB配下のWebサーバーでクライアントの実IPを得るには、X-Forwarded-Forヘッダーを参照する。',True,'ALBが付与する<b class="key">X-Forwarded-For</b>に元のクライアントIPが入る。'),
     ('ALBのmTLSでは、クライアント証明書の検証をALB自身が行える。',True,'<b class="key">verify</b>モードでトラストストアに基づき検証する。')])
c.page(l,'スティッキーセッションとスロースタート',
T(['機能','要点'],
 ['スティッキー(期間ベース)','ALBが[[AWSALB Cookie]]を発行し同一ターゲットへ固定'],
 ['スティッキー(アプリケーション)','アプリ発行のCookieを使い、ALBが[[AWSALBAPP]]で追跡'],
 ['スロースタート','新規ターゲットへのリクエストを30〜900秒かけ段階的に増加'],
 ['登録解除の遅延','削除ターゲットの処理中リクエストを待つ(既定300秒)'],
 ['クロスゾーン','ALBは常時有効(TG単位で無効化可)'])+
UL('「リクエストごとにログインを求められる」→ TGでスティッキー(アプリCookie等)を有効化','ステートレスなTGは無効、管理アプリTGのみ有効のようにTG単位で設定','{{ひっかけ}}：スロースタートは、TGに[[正常な既存ターゲットが無い]]状態で最初に登録されたターゲットには働かない'),
 ox=[('スロースタートは、正常なターゲットが1台もないTGへ最初に登録したターゲットにも適用される。',False,'既存の正常ターゲットが無い場合は<b class="key">スロースタートにならない</b>。'),
     ('スティッキーセッションはターゲットグループ単位で設定する。',True,'ルール(転送先)ごとのTGに属性として設定するため、<b class="key">TG単位</b>で有効/無効を分けられる。')])
c.page(l,'ECS/EKSとの連携',
T(['環境','構成'],
 ['ECS','[[動的ポートマッピング]]でタスクを同一ホストに複数配置しALB TGへ自動登録'],
 ['EKS(Ingress)','[[AWS Load Balancer Controller]]がIngressからALBを作成'],
 ['EKS(Service)','同Controllerが type: LoadBalancer からNLBを作成'])+
UL('PodへVPC CNIでVPCのIPを割り当てれば、ターゲットタイプ[[IP]]でPodへ直接分散','パスルール＋X-Forwarded-Forでマイクロサービスを公開しつつ実IPも取得','gRPCサービスはALBのHTTPS＋gRPC TG(HTTP/2)で公開できる'),
 ox=[('EKSのIngressからALBを自動作成するのは、AWS Load Balancer Controllerである。',True,'<b class="key">AWS Load Balancer Controller</b>がIngress→ALB、Service→NLBを管理する。')])

# ---------- L2 NLB
l=c.lesson('Network Load Balancer',['NLB基本','TLSとパススルー','ターゲット・IP保持','AZとクロスゾーン','ALBとの使い分け'])
c.page(l,'NLBの基本',
UL('L4(TCP/UDP/TCP_UDP/TLS)、超低遅延・高スループット','AZごとに[[静的IP]](Elastic IP割当・プライベートIP指定も可)','セキュリティグループをNLBに関連付け可能(ターゲット側でNLBのSGを参照できる)','AWS PrivateLink(エンドポイントサービス)の前段に置ける','ヘルスチェック(TCP/HTTP/HTTPS)で異常ターゲットを除外')+
T(['比較','ALB','NLB'],['静的IP','不可','[[可能]]'],['UDP','不可','可能'],['WAF','可能','[[不可]]'])+
P('クライアントのファイアウォール許可やDNS不可のIoTには、固定IPを持つNLB(またはGlobal Accelerator)が候補。'),
 ox=[('NLBはAZごとに静的IPアドレス(EIP)を持たせられる。',True,'NLBは各AZのサブネットに<b class="key">静的IP</b>/EIPを割り当てられる。'),
     ('NLBにはAWS WAFを関連付けられる。',False,'WAFの関連付け先はALB等のL7サービス。<b class="key">NLBは非対応</b>。')])
c.page(l,'TLSリスナーとTCPパススルー',
T(['リスナー','TLSの扱い','用途'],
 ['[[TLS]]','NLBで終端(ACM証明書)、ターゲットへ平文または再暗号化','証明書管理をNLBに集約'],
 ['[[TCP]]','暗号化したままパススルー','NLBで復号せず[[エンドツーエンド暗号化]]'])+
UL('「アプリの証明書でクライアント〜EC2を終端せず暗号化」→ TCP:443リスナー＋EC2側でSSL終端','「途中復号なし・Auto Scalingへ分散」→ TCPリスナーのNLB','UDPはTLSにならない(TCP/TLSのみ)'),
 ox=[('NLBのTCPリスナーはTLSを復号せずターゲットへ通すため、エンドツーエンド暗号化に使える。',True,'<b class="key">TCPリスナー</b>はパススルー。終端はEC2側で行う。')],
 diagram=D('''
!include <awslib/General/Client>
!include <awslib/NetworkingContentDelivery/ElasticLoadBalancingNetworkLoadBalancer>
!include <awslib/Compute/EC2Instance>
left to right direction
Client(c,"クライアント","")
ElasticLoadBalancingNetworkLoadBalancer(nlb,"NLB","TCP:443 リスナー")
EC2Instance(ec2,"Auto Scaling EC2","TLS終端")
c --> nlb : TLS(暗号化のまま)
nlb --> ec2 : パススルー'''))
c.page(l,'ターゲットとクライアントIP保持',
T(['ターゲット種別','送信元IP'],
 ['インスタンスID','既定で[[クライアントIPを保持]]'],
 ['IP','既定ではNLB側のIPになりうる → [[Proxy Protocol v2]]で通知'])+
UL('オンプレのサーバーはIPターゲットとして登録可(DX/VPN経由)。HTTPSの分散＋送信元IPアフィニティ(スティッキー)にも対応','Proxy Protocol v2はTGの属性で有効化し、受信側アプリ/サーバーが解釈できる必要がある','EKS：NLB＋IPターゲットで[[externalTrafficPolicy: Local]]にするとPodに元のクライアントIPが届く'),
 ox=[('オンプレのWebサーバーへ送信元IPを渡したい場合、IPターゲットではProxy Protocol v2を有効にする。',True,'IPターゲットでは送信元IPが保持されないため<b class="key">Proxy Protocol v2</b>でヘッダー付与する。'),
     ('NLBはオンプレのIPをターゲットとして登録できない。',False,'IPターゲットとして<b class="key">DX/VPN越しのオンプレ</b>も登録できる。')])
c.page(l,'AZ有効化とクロスゾーン負荷分散',
T(['項目','NLBの挙動'],
 ['AZの有効化','NLB側で[[AZを有効化]]しないと、そのAZのターゲットにトラフィックは届かない'],
 ['クロスゾーン','既定で[[無効]](ALBは有効)'],
 ['有効時','AZ間でターゲット数に応じ均等分散、AZ間データ転送料金が発生'],
 ['無効時','各AZのNLBノードは自AZのターゲットのみへ分散'])+
UL('新AZにターゲットを追加しても、NLBで当該AZを有効にしていなければ通信不可','AZ内通信を優先してコストを抑える：クロスゾーンを無効にし、クライアントは[[AZ別DNS名]]で自AZのNLBを引く','ヘルスチェックで異常ターゲットを素早く除外でき、CloudFrontオリジンの前段にNLBを置く構成でも切替が早くなる'),
 ox=[('NLBは、クロスゾーン負荷分散が既定で有効である。',False,'NLBは既定で<b class="key">無効</b>。有効化するとAZ間通信料が発生する。'),
     ('新しいAZにターゲットを追加しても、NLBでそのAZを有効にしなければトラフィックは届かない。',True,'NLBは<b class="key">有効化したAZ</b>のノードにだけ通信が届く。')])
c.page(l,'ALB・NLB・Global Acceleratorの選択',
T(['要件','選択'],
 ['パス/ホストルーティング、WAF、認証','[[ALB]]'],
 ['静的IP、UDP、TLSパススルー、低遅延','[[NLB]]'],
 ['透過的な第三者FW検査','GWLB'],
 ['グローバル静的IP＋バックボーン経由','[[Global Accelerator]]＋ALB/NLB'])+
UL('AWSとオンプレ両方のWebサーバーへHTTPSを分散＋セッション固定：ALB(IP TG＋スティッキー)でもNLB(IP TG＋送信元IPアフィニティ)でも実現可。設問の追加要件(L7要件か否か)で決める','静的IPが要る・WAFが不要ならNLB、パスやWAFが要るならALB'),
 ox=[('パスベースルーティングが必須ならNLBではなくALBを選ぶ。',True,'L7のルール条件を持つのは<b class="key">ALB</b>のみ。')])

# ---------- L3 GWLB
l=c.lesson('Gateway Load Balancer',['GWLBの仕組み','ルーティング設計','クロスアカウント','可用性・NAT'])
c.page(l,'GWLBの仕組み',
UL('L3で動作し、あらゆるIPトラフィックをアプライアンスへ透過転送','アプライアンスとの間は[[GENEVE(UDP 6081)]]でカプセル化','GWLBは[[ロードバランサー＋透過ゲートウェイ]]を兼ねる','トラフィックの出入口は[[GWLBエンドポイント(GWLBE)]](PrivateLinkの一種)','5タプルでフローを同一アプライアンスに固定(対称性)')+
T(['要素','役割'],['GWLB','アプライアンス群のL3分散'],['GWLBE','各VPCサブネットに置く転送入口(ルートのターゲット)'],['アプライアンス','FW/IPS等のEC2フリート(Auto Scaling可)']),
 ox=[('GWLBとアプライアンス間の通信はGENEVEでカプセル化される。',True,'<b class="key">GENEVE</b>(UDP 6081)でカプセル化して元のパケットを透過的に渡す。'),
     ('GWLBエンドポイントはルートテーブルのターゲットとして指定できる。',True,'GWLBEをルート宛先にすることでトラフィックを<b class="key">GWLB経由</b>で検査へ流す。')],
 diagram=D('''
!include <awslib/NetworkingContentDelivery/ElasticLoadBalancingGatewayLoadBalancer>
!include <awslib/NetworkingContentDelivery/VPCEndpoints>
!include <awslib/Compute/EC2Instance>
left to right direction
VPCEndpoints(e,"GWLBエンドポイント","アプリVPC")
ElasticLoadBalancingGatewayLoadBalancer(g,"GWLB","検査VPC")
EC2Instance(a1,"FWアプライアンス1","AZ-a")
EC2Instance(a2,"FWアプライアンス2","AZ-b")
e --> g : PrivateLink
g --> a1 : GENEVE UDP 6081
g --> a2 : GENEVE UDP 6081'''))
c.page(l,'ルーティング設計(インターネット出入口)',
H('アウトバウンド(スポーク → インターネット)')+
UL('① ワークロードのサブネットRT：0.0.0.0/0 → [[GWLBE]]','② GWLB → アプライアンスで検査 → GWLBへ戻す','③ GWLBEサブネットのRT：0.0.0.0/0 → [[IGW]] → インターネット')+
H('インバウンド(インターネット → EC2)')+
UL('IGWに[[エッジ関連付け]]したRT：ワークロードサブネットCIDR → GWLBE','ワークロードサブネットRT：0.0.0.0/0 → 同GWLBE(戻りも検査)','「環境を変えず全流入をFW群で検査」= GWLBE作成＋IGWエッジRT＋サブネットRT更新'),
 ox=[('インターネットからの流入をGWLB経由で検査するには、IGWにエッジ関連付けしたルートテーブルで宛先をGWLBEへ向ける。',True,'<b class="key">エッジ関連付け</b>RTで着信トラフィックをGWLBEへ誘導する。')],
 diagram=D('''
!include <awslib/General/Internet>
!include <awslib/NetworkingContentDelivery/VPCInternetGateway>
!include <awslib/NetworkingContentDelivery/VPCEndpoints>
!include <awslib/NetworkingContentDelivery/ElasticLoadBalancingGatewayLoadBalancer>
!include <awslib/Compute/EC2Instance>
left to right direction
Internet(i,"インターネット","")
VPCInternetGateway(igw,"IGW","エッジRT: 宛先→GWLBE")
VPCEndpoints(e,"GWLBE","検査入口")
ElasticLoadBalancingGatewayLoadBalancer(g,"GWLB","")
EC2Instance(fw,"FWアプライアンス","")
EC2Instance(web,"Webサーバー","")
i --> igw
igw --> e : ①
e --> g : ②
g --> fw : ③検査
e --> web : ④検査後'''))
c.page(l,'クロスアカウント検査(エンドポイントサービス)',
UL('検査(セキュリティ)VPC側で、GWLBを[[VPCエンドポイントサービス]]として公開','各アプリVPC(別アカウント可)に[[GWLBエンドポイント]]を作成し、ルートテーブルのターゲットに設定','サービス側でアカウント/Organizationを許可し、必要なら承諾を要求','WorkSpacesのVPC AからVPC B(別アカウント)のFWへ通す場合もこの構成')+
T(['TGW経由の集中検査','注意'],['検査VPCアタッチメントで[[アプライアンスモード]]有効','AZ間の往復経路が非対称にならないようにする']),
 ox=[('別アカウントVPCのFWで検査させるには、FW側VPCのGWLBをエンドポイントサービスとして公開し、利用側にGWLBエンドポイントを作る。',True,'<b class="key">エンドポイントサービス</b>＋GWLBEの組合せが標準構成。')])
c.page(l,'可用性・NAT・コスト',
UL('AZごとにアプライアンスが1台だと障害時に断。[[AZごとに複数台]]配置','GWLBの[[クロスゾーン負荷分散]]は既定で無効。有効にすれば他AZのアプライアンスへ退避可','コスト効率の高いNAT：アプライアンスにパブリック/プライベートの[[2つのNIC]]を持たせ、アプライアンス自身がNATして直接IGWへ出す','医療等で暗号化＋検査＋DDoSなら：MACsec対応のDX、GWLB＋第三者FW、Shield Advancedを組み合わせる')+
T(['障害要因','対策'],['アプライアンス障害','ヘルスチェックで自動除外、Auto Scalingで補充'],['AZ全体障害','クロスゾーン有効化＋他AZにも台数']),
 ox=[('GWLBのクロスゾーン負荷分散は既定で有効である。',False,'GWLBも既定は<b class="key">無効</b>。耐障害性のため必要に応じ有効化する。'),
     ('FWアプライアンスのNICを分離してアプライアンス側でNATする構成は、GWLB＋追加NATを置くより費用を抑えやすい。',True,'<b class="key">アプライアンスNAT</b>によりNAT GWの追加課金を避けられる。')])

# ---------- L4 CloudFront
l=c.lesson('Amazon CloudFront',['基本','HTTPS','オリジン保護','エッジ関数・暗号化','オリジン可用性'])
c.page(l,'CloudFrontの基本',
UL('世界中の[[エッジロケーション]]でコンテンツをキャッシュし、低遅延・オリジン負荷軽減','オリジン：S3、ALB/NLB、EC2、任意のHTTPサーバー、[[VPCオリジン]](プライベートサブネット内ALB/NLB/EC2)','[[キャッシュ動作]]でパスパターン別にオリジン・TTL・許可メソッドを分ける','S3は[[OAC]](オリジンアクセスコントロール)でCloudFront経由のみに制限','静的コンテンツ中心ならALBのみより低レイテンシ・低コスト')+
T(['目的','機能'],['限定配布','署名付きURL/Cookie、地理制限'],['攻撃防御','AWS WAF、Shield'],['更新反映','キャッシュ無効化(Invalidation)']),
 ox=[('CloudFrontのオリジンにはALBを指定できる。',True,'ALBは<b class="key">カスタムオリジン</b>として指定でき、動的コンテンツも配信できる。'),
     ('S3オリジンをCloudFront経由のみに制限するにはOAC(オリジンアクセスコントロール)を使う。',True,'<b class="key">OAC</b>でバケットへの直接アクセスを防ぐ。')])
c.page(l,'HTTPSと証明書',
T(['区間','設定'],
 ['ビューア→CloudFront','ビューアプロトコルポリシー：[[HTTPSへリダイレクト]]/HTTPSのみ'],
 ['CloudFront→オリジン','オリジンプロトコルポリシー：HTTPSのみ'],
 ['独自ドメイン証明書','[[ACMのus-east-1]]で発行(CloudFront用の制約)'],
 ['ALB側の証明書','ALBのリージョンのACM。ホスト名が一致する必要'])+
UL('全区間HTTPS化：CloudFrontのカスタム証明書＋リダイレクト、ALBにACM証明書のHTTPSリスナー(HTTP削除)、EC2も証明書付きHTTPS TG','独自ドメインでは[[SNI]]が一般的(専用IPは追加料金)','ALBのALPN・TLSポリシーでビューア側暗号強度を制御'),
 ox=[('CloudFrontで使う独自ドメインのACM証明書は、us-east-1リージョンで発行する。',True,'CloudFrontはグローバルサービスで、証明書は<b class="key">us-east-1</b>のACMから参照する。'),
     ('CloudFront〜オリジン間の暗号化は、ビューアプロトコルポリシーで決まる。',False,'オリジン側は<b class="key">オリジンプロトコルポリシー</b>で設定する。')])
c.page(l,'オリジン(ALB)をCloudFront経由のみにする',
T(['手段','内容'],
 ['[[マネージドプレフィックスリスト]]','ALBのSGにCloudFront専用の AWS管理PL(com.amazonaws.global.cloudfront.origin-facing)を許可。IP更新に自動追従'],
 ['カスタムヘッダー','CloudFrontが付与する秘密ヘッダーをALBルールで検証'],
 ['[[VPCオリジン]]','ALBをプライベートサブネットに置きIGW不要'],
 ['WAF','CloudFront側にWeb ACLを適用'])+
UL('最も運用が軽いのは、ALBのSGへ[[CloudFrontのマネージドプレフィックスリスト]]を指定する方法','IPレンジを手で列挙するとSGの上限・追従漏れが発生する'),
 ox=[('ALBへのアクセスをCloudFrontに限定するには、ALBのSGにCloudFrontのAWS管理プレフィックスリストを許可する。',True,'<b class="key">マネージドプレフィックスリスト</b>はAWSが更新するため運用負荷が最小。')],
 diagram=D('''
!include <awslib/General/Users>
!include <awslib/NetworkingContentDelivery/CloudFront>
!include <awslib/SecurityIdentityCompliance/WAF>
!include <awslib/NetworkingContentDelivery/ElasticLoadBalancingApplicationLoadBalancer>
!include <awslib/Compute/EC2Instance>
left to right direction
Users(u,"ユーザー","")
CloudFront(cf,"CloudFront","HTTPS")
WAF(w,"AWS WAF","Web ACL")
ElasticLoadBalancingApplicationLoadBalancer(alb,"ALB","SG: CloudFront PLのみ許可")
EC2Instance(ec2,"EC2","HTTPS TG")
u --> cf : HTTPS
w ..> cf : 関連付け
cf --> alb : HTTPS(オリジン)
alb --> ec2 : HTTPS'''))
c.page(l,'エッジ関数・署名・フィールドレベル暗号化',
T(['項目','CloudFront Functions','Lambda@Edge'],
 ['言語','JavaScript','Node.js/Python'],
 ['イベント','ビューアリクエスト/レスポンスのみ','[[ビューア＋オリジン]]の4イベント'],
 ['実行時間・外部通信','極短時間・ネットワーク不可','数秒・[[外部通信可]]'],
 ['コスト','低','高め'])+
UL('エッジで認証トークン(JWT等)を検証：ビューアリクエストで実行し、未認証は拒否/リダイレクト','署名付きURL/Cookieで有料コンテンツを配布','[[フィールドレベル暗号化]]：CloudFrontに[[公開鍵]]を登録し、指定フィールド(カード番号等)をエッジで暗号化。復号できるのは秘密鍵を持つ後段のみ'),
 ox=[('フィールドレベル暗号化では、CloudFrontに登録した公開鍵でエッジにて指定フィールドを暗号化する。',True,'<b class="key">公開鍵</b>で暗号化し、秘密鍵を持つバックエンドだけが復号できる。'),
     ('CloudFront Functionsは、オリジンリクエストのイベントでも実行できる。',False,'Functionsは<b class="key">ビューアのリクエスト/レスポンス</b>のみ。オリジンイベントはLambda@Edge。')])
c.page(l,'オリジンの可用性とフェイルオーバー',
UL('[[オリジングループ]]：プライマリ/セカンダリを指定し、特定のHTTPステータス(5xx等)や接続失敗でセカンダリへ切替(GET/HEAD/OPTIONS)','ヘルスチェックで素早く切り替えたい場合：各オリジンの前に[[NLB]]を置き、CloudFrontのオリジンはNLBとする(ライブ配信で数秒〜十数秒の切替要件)','世界中の企業顧客へALB上アプリを低遅延で提供：[[CloudFront]]をALBの前段に置く','静的コンテンツ＋ALBまでの暗号化：ALBのHTTPSリスナー＋CloudFrontでHTTPS強制')+
T(['目的','機能'],['フェイルオーバー','オリジングループ'],['負荷軽減','Origin Shield(集約キャッシュ層)'],['地域制限','地理的制限']),
 ox=[('CloudFrontのオリジングループは、ステータスコードなどを契機にセカンダリオリジンへ切り替えられる。',True,'<b class="key">オリジングループ</b>でプライマリ失敗時に切り替わる。')])

# ---------- L5 GA
l=c.lesson('AWS Global Accelerator',['概要','構成要素','活用パターン'])
c.page(l,'Global Acceleratorの概要',
UL('固定の[[静的エニーキャストIP]](2つ)をAWSエッジで受け、[[AWSグローバルバックボーン]]でリージョンへ転送','TCP/UDPに対応(HTTP以外も可)、DNS非依存のIoT等にも向く','エンドポイント：ALB、NLB、EC2、Elastic IP','ヘルスチェックによる数十秒以内の自動フェイルオーバー','ALB/EC2は[[クライアントIP保持]]が可能')+
T(['比較','CloudFront','Global Accelerator'],['主目的','[[キャッシュ配信]](HTTP)','[[経路最適化]](TCP/UDP、キャッシュなし)'],['IP','変動(IPレンジ公開)','固定2個']),
 ox=[('Global Acceleratorは、HTTPコンテンツをエッジにキャッシュして配信する。',False,'キャッシュは<b class="key">CloudFront</b>の役割。GAは経路最適化と静的IP。'),
     ('Global AcceleratorはUDPアプリケーションも扱える。',True,'GAは<b class="key">TCP/UDP</b>に対応する。')])
c.page(l,'構成要素とトラフィック制御',
T(['要素','内容'],
 ['アクセラレータ','静的IPを持つ最上位リソース'],
 ['リスナー','ポート/プロトコル(TCP/UDP)、クライアントアフィニティ'],
 ['[[エンドポイントグループ]]','リージョン単位。[[トラフィックダイヤル]](0〜100%)で受信割合を調整'],
 ['エンドポイント','ALB/NLB/EC2/EIP。重み付け(0〜255)'])+
UL('新リージョンへのロールアウト：新グループの[[ダイヤルを段階的に上げる]]','障害・メンテ時：[[ダイヤルを0%]]にしてトラフィックを退避'),
 ox=[('トラフィックダイヤルは、リージョンのエンドポイントグループへ向かうトラフィック割合を制御する。',True,'<b class="key">トラフィックダイヤル</b>はエンドポイントグループ単位の割合(0〜100%)。')],
 diagram=D('''
!include <awslib/General/Users>
!include <awslib/NetworkingContentDelivery/GlobalAccelerator>
!include <awslib/NetworkingContentDelivery/ElasticLoadBalancingNetworkLoadBalancer>
!include <awslib/Compute/EC2Instance>
left to right direction
Users(u,"世界のユーザー","")
GlobalAccelerator(ga,"Global Accelerator","静的エニーキャストIP")
ElasticLoadBalancingNetworkLoadBalancer(n1,"NLB 東京","ダイヤル 90%")
ElasticLoadBalancingNetworkLoadBalancer(n2,"NLB 新リージョン","ダイヤル 10%")
EC2Instance(e1,"EC2群","")
EC2Instance(e2,"EC2群","")
u --> ga : 最寄りエッジ→バックボーン
ga --> n1
ga --> n2
n1 --> e1
n2 --> e2'''))
c.page(l,'活用パターン',
T(['要件','構成'],
 ['独自TCP/UDPアプリを低遅延、DNS名は維持','GAの静的IP＋[[Route 53エイリアス]]'],
 ['DNS解決できないIoTの接続先を固定','GAの[[固定IP]]を前段、背後にNLB(Auto Scaling)'],
 ['南アジア等でUDPのパケット損失','[[早期にバックボーン取込]]で経路最適化'],
 ['別アカウントのALBを公開','ネットワークアカウントのGA＋[[クロスアカウントのエンドポイント]]'],
 ['ALBをIGW経由で直接公開したくない','プライベートサブネットのALBをGAのエンドポイントに(VPCにIGWが必要)'],
 ['8リージョンのALBを単一ドメインで最小遅延','Route 53レイテンシールーティング、GA、ACM(ALB用証明書)'])+
UL('GAのエンドポイントにはALBを追加でき、リージョン間フェイルオーバーも自動'),
 ox=[('DNS名を引けないIoTデバイスの接続先として、Global Acceleratorの静的IPを利用できる。',True,'GAの<b class="key">固定IP</b>へ直接接続でき、背後のリージョンを変えてもIPは不変。'),
     ('別アカウントのALBは、Global Acceleratorのエンドポイントにできない。',False,'<b class="key">クロスアカウント</b>のエンドポイント(アタッチメント)に対応している。')])

# ---------- chapter test
M='ELB'
c.ct('ALB','次の要件を満たす最も運用効率の高い構成を1つ選択してください。','URLパスでマイクロサービスへ振り分け、HTTPS/TLSはロードバランサーで終端する。Webサーバー側でクライアントの実IPをログに残したい。',
 ['ALBのHTTPSリスナーとパスルールを使い、X-Forwarded-Forヘッダーで実IPを取得する','NLBのTLSリスナーを使い、ターゲットのセキュリティグループでIPを取得する','NLBのTCPリスナーでパススルーし、URLをEC2で判定する','GWLBでパスを判定し、GWLBエンドポイントでTLSを終端する'],1,
 'パス条件はL7のALBのみ。ALBはプロキシのため実IPはX-Forwarded-Forヘッダーで得る。NLB/GWLBはパスルールを持たない。','ALBのリスナーとルール／クライアントIP')
c.ct('ALB','ログイン済みのユーザーが、リクエストごとに再ログインを求められています。原因と対処として最も適切なものを選択してください。','アプリは複数のEC2にALBで分散され、セッション情報は各インスタンスのメモリに保持されている。',
 ['ALBのターゲットグループでスティッキーセッション(アプリケーションCookie)を有効にする','ALBのクロスゾーン負荷分散を無効にする','リスナーのセキュリティポリシーを変更する','ALBをNLBに置き換え、UDPリスナーを使用する'],1,
 'セッションがターゲットローカルのため、同一ターゲットへ固定する必要がある。ALBはTGのスティッキーセッション(期間/アプリケーションCookie)で固定できる。','スティッキーセッション')
c.ct('ALB','新規ターゲットを追加してもスロースタートが機能しません。考えられる原因を1つ選択してください。','ALBのターゲットグループにスロースタート(120秒)を設定した。ターゲットが0台の状態で最初の1台を登録した。',
 ['ターゲットグループに正常な既存ターゲットが存在しないため、スロースタートが適用されない','スロースタートはNLBでしか使えない','スロースタートはHTTPSリスナーでは動作しない','スロースタートの設定値は10秒以下でなければならない'],1,
 '既存の正常ターゲットが無い場合、新規登録ターゲットはスロースタートにならない。スロースタートは30〜900秒で、ALBのTGで利用する。','スロースタート')
c.ct('NLB','要件を満たす構成を1つ選択してください。','クライアントからEC2(アプリの証明書を使用)まで、途中で復号せずに暗号化し、EC2はAuto Scalingで増減する。',
 ['NLBにTCP:443リスナーを設定し、EC2側でTLSを終端する','ALBにHTTPSリスナーを設定しACM証明書で終端する','NLBにTLSリスナーを設定しACM証明書で終端する','CloudFrontをALBの前段に置く'],1,
 'TCPリスナーはパススルーのため、復号なしでEC2へ到達。ALBやNLBのTLSリスナーはLBで終端するため要件を満たさない。','NLBのTLSとパススルー')
c.ct('NLB','新しいAZにEC2を追加しましたが、トラフィックが届きません。原因として最も可能性が高いものを選択してください。','NLBは2つのAZで運用中。ターゲットグループには新AZのインスタンスも登録済みでヘルスチェックも正常。',
 ['NLBで新しいAZが有効化されていない','NLBはAZあたり1つしかターゲットを持てない','ターゲットグループのスティッキーが無効','NLBにWAFが関連付けられていない'],1,
 'NLBは有効化したAZのノードにのみ通信が届く。ターゲット追加だけでなくAZの有効化が必要。','AZ有効化とクロスゾーン')
c.ct('GWLB','サードパーティFWで検査する構成として正しいものを選択してください。(2つ選択)','インターネットからEC2への全流入を、既存のGWLB配下のFW群で検査したい。EC2を含むVPCにはIGWがある。',
 ['VPCにGWLBエンドポイントを作成する','IGWにエッジ関連付けしたルートテーブルで、ワークロードサブネット宛をGWLBエンドポイントへ向ける','NLBをIGWの前段に追加する','SGでFWのIPを許可する','NACLでFWをターゲットに指定する'],[1,2],
 'GWLBエンドポイントを作り、IGWのエッジルートテーブルとワークロードサブネットのルートテーブルでトラフィックを誘導する。SG/NACLは経路を変えない。','GWLBのルーティング設計')
c.ct('GWLB','FW検査の可用性を高める方法を選択してください。(2つ選択)','各AZにFWアプライアンスが1台ずつで、1台の障害で通信が途切れた。',
 ['AZごとにアプライアンスを追加する','GWLBのクロスゾーン負荷分散を有効にする','GWLBのリスナーをTLSに変更する','アプライアンスのNICをなくす','GWLBをALBに置き換える'],[1,2],
 'AZ内の冗長化とクロスゾーン有効化(既定は無効)で障害時も検査を維持できる。GWLBにTLSリスナーはなく、ALBでは透過検査できない。','GWLBの可用性')
c.ct('CloudFront','ALBへの入口をCloudFrontのみに制限するのに最も運用効率が高い方法を選択してください。','ALBはインターネット向けで、現在は0.0.0.0/0を許可している。',
 ['ALBのSGでCloudFrontのAWS管理プレフィックスリストのみを許可する','ALBのSGへCloudFrontの全IPを手動で追加する','NACLでCloudFrontのIPを手動で許可する','ALBをNLBに替える'],1,
 'AWS管理のCloudFrontプレフィックスリストを参照すれば、IPレンジの更新に自動追従する。手動列挙は追従漏れとルール上限の問題がある。','CloudFrontのオリジン保護')
c.ct('CloudFront','クレジットカード番号をエッジで暗号化し、特定のバックエンドだけが復号できるようにする構成を選択してください。(2つ選択)','CloudFront+ALB構成。ALBはHTTPSで公開。',
 ['CloudFrontに暗号化用の公開鍵を登録する','フィールドレベル暗号化の設定を作成し、対象フィールドを指定する','CloudFront Functionsで秘密鍵を保持する','ALBのセキュリティポリシーを変更する','NLBのTLSリスナーを追加する'],[1,2],
 '公開鍵登録とフィールドレベル暗号化設定により、エッジで暗号化し秘密鍵を持つ後段のみ復号可能。','フィールドレベル暗号化')
c.ct('Global Accelerator','要件を満たす構成を1つ選択してください。','独自のTCP/UDPアプリを世界中のユーザーに低遅延で提供し、新リージョンへの展開時に受信割合を段階的に増やしたい。',
 ['Global Acceleratorのエンドポイントグループのトラフィックダイヤルを調整する','CloudFrontのキャッシュ動作でUDPを配信する','ALBの重み付けTGを使う','Route 53のジオロケーションルーティングのみを使う'],1,
 'GAはTCP/UDPで静的IP・低遅延を提供し、トラフィックダイヤルでリージョンごとの受信割合を制御する。CloudFront/ALBはUDP非対応。','Global Acceleratorの構成要素')
