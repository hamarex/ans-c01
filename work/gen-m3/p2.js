module.exports = q => {
q(172,'Transit Gateway 経由で通信する EC2 インスタンス間で、1 パケットあたりのペイロードを増やしてスループットを上げたい。',
['インターフェイスの MTU を 9001 に設定する','TGW の MTU 設定を 9001 に変更する','インターフェイスの MTU を 1500 のままにする','インターフェイスの MTU を TGW の上限である 8500 以下に設定する'],[4],
'VPC 内は最大 9001 バイトのジャンボフレームだが、TGW 経由 (VPC アタッチメント) の MTU 上限は 8500 バイトで、超過パケットはドロップ/フラグメント対象となる。TGW の MTU は設定変更できない。1500 では要件を満たさない。',
['a|ec2|EC2-A (MTU 8500)','tgw|tgw|TGW (MTU上限8500)','b|ec2|EC2-B (MTU 8500)'],['a>tgw','tgw>b']);
q(173,'VPC 内とオンプレミス (VPN 接続) の双方から S3 へプライベートにアクセスさせたい。',
['VPC のゲートウェイエンドポイントのみを使う','S3 インターフェイスエンドポイントを追加し、オンプレミス DNS でそのエンドポイント経由の名前に解決させる。VPC 内は既存のゲートウェイエンドポイントを継続利用する','NAT ゲートウェイ経由でインターネットから S3 にアクセスする','パブリック VIF を追加する'],[2],
'ゲートウェイエンドポイントはオンプレミスから使えない。インターフェイスエンドポイントは VPN/DX 経由で到達でき、VPC 内は追加コストのないゲートウェイエンドポイントを継続して使える。NAT GW/パブリック VIF はプライベートアクセスではない。',
['onp|onp|オンプレ','vpn|vpn|S2S VPN','ife|vpce|S3 IFエンドポイント','gwe|vpce|S3 GWエンドポイント','ec2|ec2|VPC内EC2','s3|s3|S3'],['onp>vpn','vpn>ife','ife>s3','ec2>gwe','gwe>s3']);
q(174,'段階的移行中の複数 VPC とオンプレミス間で、双方向の DNS 解決を確立したい。',
['各 VPC にプライベートホストゾーンを作り、出力 VPC にインバウンド/アウトバウンドエンドポイントとオンプレ向け転送ルールを配置する','各 VPC にパブリックホストゾーンを作成する','すべての VPC に EC2 DNS サーバーを置く','オンプレ DNS を VPC の DHCP オプションセットに設定する'],[1],
'PHZ で VPC 内の名前を管理し、集約したエンドポイントでオンプレ↔AWS の双方向転送を行うのが標準構成。パブリックホストゾーンは内部名の公開になり、EC2 DNS は運用負荷が高い。DHCP オプションでは AWS 内部名が解決できなくなる。',
['onp|onp|オンプレDNS','e|res|IN/OUT EP (出力VPC)','phz|hz|PHZ','v|vpc|各VPC'],['onp<>e','e<>v','v>phz']);
q(175,'環境を作り直さずに侵入防止 (IPS) を追加したい。VPC 数は固定的で、VPC 間は暗号化されていない。',
['各 VPC に AWS Network Firewall を分散配置する','AWS WAF を各 VPC に関連付ける','セキュリティグループを強化する','Route 53 Resolver DNS Firewall を使う'],[1],
'Network Firewall は IPS (Suricata 互換ルール) を提供する。VPC 数が固定的で既存構成を維持する場合、各 VPC への分散配置が最小変更。WAF は L7 HTTP、SG はステートフルフィルタで IPS ではなく、DNS Firewall は DNS のみ。',
['v1|vpc|VPC-1','f1|nfw|Network Firewall','v2|vpc|VPC-2','f2|nfw|Network Firewall','peer|peer|ピアリング'],['v1>f1','f1>peer','peer>f2','f2>v2']);
q(176,'Direct Connect 接続にレイヤー 2 暗号化 (MACsec) を導入したい。3 つ選択してください。',
['MACsec に対応した専用接続で LAG を作成する','Site-to-Site VPN を Direct Connect の上に追加する','CAK/CKN を作成して接続に関連付ける','パブリック VIF を作成する','LAG の暗号化モードを設定する (must encrypt / should encrypt)','VPC フローログを有効にする'],[1,3,5],
'MACsec は MACsec 対応の専用接続/LAG で利用でき、CAK/CKN (Connectivity Association Key/Name) を接続に関連付け、暗号化モード (should/must encrypt) を設定する。VPN は L3 の別方式、パブリック VIF やフローログは MACsec と無関係。',
['onp|onp|オンプレ(MACsec対応)','lag|dx|DX LAG (MACsec)','aws|dxgw|AWS'],['onp>lag:CAK/CKN','lag>aws']);
q(177,'EKS 上の gRPC サービスで、クライアントからバックエンド Pod までを通して相互 TLS (mTLS) にしたい。ロードバランサーで TLS を終端しない。',
['AWS Load Balancer Controller で HTTPS リスナーの ALB を作成する','AWS Load Balancer Controller で NLB (TCP リスナー) を作成し、Pod 側で mTLS を終端する','CloudFront を前段に置く','API Gateway REST API を前段に置く'],[2],
'ALB の HTTPS リスナーは TLS を終端するため、クライアント〜Pod の end-to-end mTLS にならない。NLB の TCP リスナー (パススルー) なら Pod がクライアント証明書を直接検証できる。CloudFront/API Gateway も TLS を終端する。',
['c|users|gRPC クライアント','nlb|nlb|NLB (TCP)','pod|eks|Pod (mTLS終端)'],['c>nlb:TLSパススルー','nlb>pod']);
q(178,'SD-WAN 拠点と AWS を多数の VPN で接続しており、帯域・ルート数の制限とコストが課題。サードパーティ SD-WAN と AWS をネイティブに統合して解消したい。',
['VGW を追加して VPN を増やす','Transit Gateway と Transit Gateway Connect アタッチメント (GRE) を使う','VPC ピアリングで SD-WAN アプライアンスを接続する','Direct Connect のパブリック VIF を使う'],[2],
'Transit Gateway Connect は GRE と BGP でサードパーティ SD-WAN アプライアンスと TGW を統合し、VPN より高い帯域 (GRE トンネルあたり最大 5 Gbps) を得られる。VGW 追加や ピアリングは制約を解消しない。',
['sd|srv|SD-WAN アプライアンス','tgw|tgw|Transit Gateway','v|vpc|VPC 群'],['sd>tgw:Connect (GRE/BGP)','tgw>v']);
q(179,'パブリック IP を使わず暗号化された VPN を構成し、複数 VPC へ拡張したい。DX を利用する。3 つ選択してください。',
['TGW と DXGW を関連付ける','VGW を各 VPC に作成してパブリック VIF に接続する','TGW にプライベート CIDR ブロックを割り当てる','インターネット経由の VPN を追加する','トランジット VIF 上でプライベート IP VPN を構成する','Client VPN を構成する'],[1,3,5],
'プライベート IP VPN は DX のトランジット VIF 上で IPsec を張る機能で、TGW と DXGW の関連付け、TGW のプライベート CIDR (トンネル外側 IP 用) が必要。パブリック IP もインターネットも不要。Client VPN は用途が異なる。',
['onp|onp|オンプレ','dx|dx|DX トランジットVIF','dxgw|dxgw|DXGW','tgw|tgw|TGW (プライベートVPN)','v|vpc|VPC 群'],['onp>dx','dx>dxgw','dxgw>tgw','tgw>v']);
q(180,'パブリックサブネットの EC2 の Web サーバーにインターネットから HTTP でアクセスできない。NACL はインバウンド 80 のみ許可している。',
['NACL のインバウンドで 443 も許可する','セキュリティグループのアウトバウンドを許可する','NACL のアウトバウンドでエフェメラルポート (1024-65535) を許可する','NACL のアウトバウンドで 80 を許可する'],[3],
'NACL はステートレスで、応答トラフィックも別途許可が必要。応答の宛先ポートはクライアントのエフェメラルポート (1024-65535) なので、アウトバウンドでこれを許可する。SG はステートフルで応答許可不要。アウトバウンド 80 は応答の宛先ポートと異なる。',
['u|inet|インターネット','igw|igw|IGW','ec2|ec2|Webサーバー(NACL)'],['u>igw','igw>ec2']);
q(181,'Route 53 のパブリックホストゾーンに対するクエリ数を把握したい。',
['VPC フローログを参照する','CloudWatch の AWS/Route53 名前空間の DNSQueries メトリクスを参照する','CloudTrail のログを参照する','Route 53 Resolver クエリログを参照する'],[2],
'パブリックホストゾーンへのクエリ数は AWS/Route53 の DNSQueries メトリクス (us-east-1) で確認できる。フローログ/CloudTrail は DNS クエリ数を示さず、Resolver クエリログは VPC 内からのクエリが対象。',
['hz|hz|パブリックホストゾーン','cw|cw|CloudWatch DNSQueries'],['hz>cw:メトリクス']);
q(182,'AWS Network Firewall のフローログを最短の構成で OpenSearch Service に届けたい。',
['ログを S3 に出し、Lambda で OpenSearch に取り込む','Kinesis Data Firehose を OpenSearch 宛てに作成し、ファイアウォールのログ送信先に指定する','CloudWatch Logs に出し、手動でエクスポートする','EC2 にログエージェントを導入する'],[2],
'Network Firewall のログは Firehose を直接送信先にでき、Firehose から OpenSearch へ配信できる。S3+Lambda や手動エクスポート、EC2 エージェントは構成要素が多い。',
['nfw|nfw|Network Firewall','kin|kin|Firehose','os|os|OpenSearch'],['nfw>kin','kin>os']);
q(183,'買収先 B 社の Transit Gateway を、A 社の既存 Direct Connect / DXGW 経由でオンプレミスから利用したい。',
['B 社の TGW の所有アカウントで関連付け提案を作成し、A 社の DXGW 側で承認する','A 社が B 社の TGW を RAM で共有する','B 社が新規 DX 接続を購入する','A 社と B 社の TGW をピアリングする'],[1],
'DXGW と別アカウントの TGW の関連付けは、TGW 所有者が関連付け提案を作成し、DXGW 所有者が承認する。許可プレフィックスも提案時に指定する。TGW の RAM 共有は VPC アタッチ用で DXGW 関連付けの手段ではない。',
['onp|onp|オンプレ','dxgw|dxgw|A社 DXGW','tgw|tgw|B社 TGW'],['onp>dxgw:DX','tgw>dxgw:関連付け提案','dxgw>tgw:承認']);
q(184,'新サービス VPC と既存本番 VPC を、最小の影響で統合したい。両 VPC の CIDR は重複している。',
['VPC ピアリングを作成する','Transit Gateway に両方をアタッチする','新サービス側で NLB 前段のエンドポイントサービスを公開し、本番 VPC からインターフェイスエンドポイントで接続する','本番 VPC の CIDR を変更する'],[3],
'PrivateLink は CIDR 重複と無関係に、特定サービスのみ一方向で公開でき影響が最小。ピアリング/TGW は重複 CIDR 不可で、CIDR 変更は影響が大きい。',
['prod|vpc|本番VPC','ep|vpce|IFエンドポイント','svc|plink|エンドポイントサービス','nlb|nlb|NLB','new|ec2|新サービス'],['prod>ep','ep>svc','svc>nlb','nlb>new']);
q(185,'既存の Site-to-Site VPN では IPv6 が通らない。IPv6 を使えるようにするための最小運用の方法は。',
['既存 VPN 接続のトンネル内部 IP バージョンを IPv6 に変更する','VGW に IPv6 CIDR を追加する','IPv6 トンネル内部 IP 対応の新しい VPN 接続 (TGW ターゲット) を作成する','NAT64 を構成する'],[3],
'VPN 接続のトンネル内部 IP バージョンは作成後に変更できないため、IPv6 対応の新規接続を作成する (IPv6 内部トンネルは TGW ターゲットの VPN で利用可)。VGW CIDR や NAT64 では解決しない。',
['cgw|cgw|CGW','vpn|vpn|新 VPN (IPv6)','tgw|tgw|TGW','v|vpc|VPC (IPv6)'],['cgw>vpn','vpn>tgw','tgw>v']);
q(186,'回線障害・ルーター障害にも耐える、最大限に冗長な Direct Connect 構成にしたい。',
['1 ロケーションに 4 本の接続を同一ルーターで終端する','2 つのロケーションに 2 本ずつ (計 4 本)、各ロケーションに別々のルーターで終端する','1 ロケーションに 2 本の接続と VPN をバックアップにする','1 本の 100 Gbps 接続を使う'],[2],
'最大レジリエンシーは 2 ロケーション以上に別々の接続・デバイスで冗長化する。単一ロケーション/単一ルーター/単一接続は障害点が残る。',
['onp|onp|オンプレ','l1|dx|DX ロケーション1 x2','l2|dx|DX ロケーション2 x2','aws|dxgw|AWS'],['onp>l1','onp>l2','l1>aws','l2>aws']);
q(187,'ECS 上のアプリを、他アカウント/VPC の利用者へスケーラブルに公開したい。',
['ECS サービスで NLB を使い、その NLB のエンドポイントサービスを共有する','ECS サービスをパブリック IP で公開する','VPC ピアリングを全利用者と作成する','Transit Gateway を共有する'],[1],
'NLB を ECS のロードバランサーにし、エンドポイントサービスとして公開すれば、利用者側はインターフェイスエンドポイントで接続でき、スケールも容易。ピアリングは数に限界があり、パブリック公開は不要。',
['u|vpce|利用者 IFエンドポイント','svc|plink|エンドポイントサービス','nlb|nlb|NLB','ecs|ecs|ECS サービス'],['u>svc','svc>nlb','nlb>ecs']);
q(188,'ライブ配信で、オリジン障害時に約 15 秒以内にセカンダリオリジンへ切り替えたい。CloudFront を利用する。',
['Route 53 フェイルオーバーで TTL を 60 秒にする','オリジングループを作成し、接続試行回数・接続タイムアウトを短く設定してフェイルオーバーさせる','オリジンのタイムアウトを最大にする','Global Accelerator を追加する'],[2],
'CloudFront のオリジングループは指定 HTTP ステータスや接続タイムアウトでセカンダリに切替え、接続試行回数 (1〜3) と接続タイムアウト (1〜10 秒) で検知時間を短縮できる。DNS の TTL は切替が遅く、タイムアウトを長くすると逆効果。',
['u|users|視聴者','cf|cf|CloudFront オリジングループ','p|ec2|プライマリ','s|ec2|セカンダリ'],['u>cf','cf>p:通常','cf>s:障害時']);
q(189,'Linux と Windows の EC2 を CLI で、ロールベースのアクセス制御で管理しつつ、保守負荷を最小にしたい。インスタンスはインターネットに出られない。',
['踏み台サーバーを SSH/RDP で運用する','SSM Agent と Session Manager を使い、ssm/ssmmessages/ec2messages の VPC エンドポイントを作成する','各インスタンスにパブリック IP を付ける','VPN で各インスタンスに SSH する'],[2],
'Session Manager は IAM でアクセス制御でき、インバウンドポート不要。プライベートサブネットでは ssm・ssmmessages・ec2messages のインターフェイスエンドポイントで到達する。踏み台/パブリック IP は運用・セキュリティ負荷が高い。',
['u|user|管理者','sm|sm|Session Manager','vpce|vpce|VPCエンドポイント','ec2|ec2|EC2'],['u>sm','sm>vpce','vpce>ec2']);
q(190,'ネットワークアカウントで VPC を集中管理し、他チームのアカウントに使わせたい。IPv4/IPv6 対応で外向き通信も必要。3 つ選択してください。',
['ネットワークアカウントに IPv4/IPv6 デュアルスタックの VPC とサブネットを作成する','VPC 全体を RAM で共有する','RAM でサブネットを他アカウントに共有する','各アカウントにピアリングを作成する','ルートテーブルを RAM で共有する','IGW、Egress-only IGW (IPv6)、NAT ゲートウェイでインターネット向けルートを設定する'],[1,3,6],
'VPC 共有は RAM でサブネット単位に共有する (VPC 自体やルートテーブルは共有対象外)。外向きは IPv4 用 IGW/NAT GW、IPv6 の外向きのみは Egress-only IGW を使う。ピアリングは集中管理にならない。',
['net|vpc|ネットワークアカウント VPC','ram|ram|AWS RAM','acc|user|他チームアカウント','igw|igw|IGW/EIGW/NAT'],['net>ram:サブネット共有','ram>acc','net>igw']);
q(191,'EC2 から NAT ゲートウェイ経由の接続が、約 6 分間無通信だと切断される。',
['CloudWatch の IdleTimeoutCount を確認し、インスタンス側で TCP キープアライブを 350 秒未満に設定する','NAT ゲートウェイのタイムアウトを 10 分に変更する','NAT ゲートウェイを大きくする','NACL を変更する'],[1],
'NAT ゲートウェイのアイドルタイムアウトは 350 秒 (変更不可)。IdleTimeoutCount で確認し、クライアントで 350 秒未満の TCP キープアライブを送るのが対策。サイズ変更や NACL は無関係。',
['ec2|ec2|EC2 (keepalive)','nat|nat|NAT GW (350秒)','cw|cw|IdleTimeoutCount','dst|srv|宛先'],['ec2>nat','nat>dst','nat>cw']);
q(192,'オンプレミスから複数 VPC へ 1 Gbps の Direct Connect で、最小の運用で接続したい。',
['VPC ごとにプライベート VIF を作成する','パブリック VIF で接続する','VPC ピアリングをメッシュ構成にする','Transit Gateway を作成して VPC をアタッチし、トランジット VIF を DXGW 経由で TGW に関連付ける'],[4],
'1 Gbps の接続はトランジット VIF (1 接続につき 1 つ) をサポートする。TGW+DXGW+トランジット VIF で複数 VPC に集約できる。プライベート VIF は VPC ごとに必要で、パブリック VIF は VPC に到達しない。',
['onp|onp|オンプレ','dx|dx|DX 1Gbps','dxgw|dxgw|DXGW','tgw|tgw|TGW','v|vpc|VPC 群'],['onp>dx','dx>dxgw:トランジットVIF','dxgw>tgw','tgw>v']);
q(193,'NAT ゲートウェイを撤去しても、プライベートサブネットの EC2 の CloudWatch エージェントを動かし続けたい。3 つ選択してください。',
['CloudWatch Logs (logs) と Monitoring (monitoring) のインターフェイスエンドポイントをサブネットに作成する','CloudWatch 用のゲートウェイエンドポイントを作成する','エンドポイントのプライベート DNS を有効にする','エンドポイントをルートテーブルに関連付ける','エンドポイントのセキュリティグループで、インスタンスからの TCP 443 を許可する','NAT インスタンスを代わりに置く'],[1,3,5],
'CloudWatch はインターフェイスエンドポイント (logs・monitoring) を使う。プライベート DNS 有効化で標準のエンドポイント名が解決され、エンドポイント SG で 443 を許可する。ゲートウェイエンドポイントは S3/DynamoDB のみで、インターフェイスエンドポイントはルートテーブルではなくサブネットに配置する。',
['ec2|ec2|EC2 (CWエージェント)','vpce|vpce|IFエンドポイント logs/monitoring','cw|cw|CloudWatch'],['ec2>vpce:443','vpce>cw']);
q(194,'CDK で環境ごとに ALB 等をデプロイする際の手作業を減らしたい。2 つ選択してください。',
['環境ごとにテンプレートをコピーして手動編集する','実行時の環境変数 (CDK_DEFAULT_ACCOUNT/REGION) やコンテキストの参照で環境差分を吸収する','環境ごとに別々の CDK アプリを作る','共有アカウントの CDK Pipelines から複数環境へ配備する','AWS CLI のスクリプトで手動作成する'],[2,4],
'CDK はアカウント/リージョンの環境変数やコンテキスト参照で環境差分を吸収し、CDK Pipelines でマルチアカウント/マルチリージョンへ自動配備できる。コピー・別アプリ・手動は手作業が増える。',
['cdk|cfn|CDK アプリ','pipe|cfn|CDK Pipelines (共有アカウント)','dev|alb|Dev ALB','prd|alb|Prod ALB'],['cdk>pipe','pipe>dev','pipe>prd']);
q(195,'Site-to-Site VPN のトンネルが確立しない。原因の調査と解消方法は。',
['カスタマーゲートウェイ側のログで IKE/IPsec パラメータの不一致を確認し、VPN トンネルオプションを CGW が対応する値に制限する','VPC のルートテーブルを確認する','セキュリティグループを開放する','VGW を再作成する'],[1],
'トンネル確立失敗の主因は IKE/IPsec (暗号化・DH グループ・バージョン等) の不一致で、CGW のログで確認し、トンネルオプションで AWS 側を CGW 対応値に制限する。ルート/SG はトンネル確立後の疎通に関係する。',
['cgw|cgw|CGW (ログ確認)','vpn|vpn|VPN トンネルオプション','vgw|vgw|VGW'],['cgw<>vpn:IKE/IPsec','vpn>vgw']);
};
