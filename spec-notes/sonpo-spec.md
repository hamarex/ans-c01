# sonpo アプリ仕様（再現用）

調査対象: `/Users/hiroshi.ohama/develop/sonpo/docs`（読み取りのみ）

## 1. ファイル構成
```
docs/
  index.html  46KB  CSS+UI全部(インラインJS, vanilla, ビルド不要)
  logic.js    15KB  純ロジック(UMD: window.Logic / module.exports)
  data.js    1.0MB  `window.DATA = {...};` 1行JSON
```
- 外部ライブラリ・画像・SVG・`<img>`は一切なし。`<script src="data.js">`→`logic.js`→インラインの順で読込。
- 静的ホスティングのみ（GitHub Pages `docs/`想定）。データ生成は別(`sonpo/work/`: part_N.js, mock_*.js, build.js, validate.js, SCHEMA.md)。docs外なので対象外。

## 2. 機能・画面（view.name）
| view | 内容 |
|---|---|
| home | 全体進捗バー(レッスン完了数/総数)、「続きから」、目次、単位カード(章行: 学習/始める・章末テスト・ロック表示、総仕上げ、固定模擬試験No.ボタン)、復習(誤答数)、間違いメモ件数、設定 |
| toc | 章→レッスン(details)→ページ一覧。目次からは**閲覧のみ**(完了/位置を更新しない)。ロック章は非表示 |
| lesson | 1画面=1ページ。ページ進捗バー、本文card、「間違いをメモ」、前へ/次へ。ページに確認問題があれば「次へ(確認クイズN問)」→クイズ(○×)→次へ。回答済みなら「もう一度挑戦」 |
| break | 6ページ進めるごと(`PAGES_PER_BREAK=6`、起動中カウント)に「ここまで読みました」→続ける/今日はここまで |
| chapterend | 章の全レッスン完了後。章末テストへ |
| run | 1問ずつ即採点(章末テスト/復習)。正誤→解説→次へ。中断可 |
| ctresult | 章末テスト結果(合格で次章解放) |
| mockauth | 固定模擬試験開始前のパスワード入力(毎回。認証状態は保存しない) |
| exam | 本番形式(総仕上げ/固定模擬)。タイマー、問題番号グリッド(回答済み/フラグ/現在)、前後移動、フラグ、解答取消、未解答・フラグ一覧、終了確認、提出後は戻れない、時間切れ自動提出、ホームで中断時confirm |
| examResult | 点数/合格判定、所要時間、章別(総仕上げ)/分野別(模擬)成績、全問 or 誤答のみの解答・解説、再受験 |
| reports | 間違いメモ一覧/削除/JSON書出し |
| settings | 合格基準%(10-100)、全章開放チェック、進捗JSON書出し/読込、全消去 |

- 起動時: 保存positionのレッスンが未完了かつ章が開放済みなら、そのページを直接開く。
- `startGuard`: 模擬開始ボタン二重クリック対策(500ms/detail>1を無視)。日本語IME確定Enterでsubmitしない(isComposing/keyCode229)。
- 「間違いをメモ」: `window.prompt`→`reports.push({id,memo,ts})`。idはページID or 問題ID。

## 3. 単位・合否（logic.js の UNITS）
```js
UNITS = {
 base:{key,name:'基礎単位',chapters:[1,2],mcN:50,pt:2,maxPt:100,passPt:70,timeMin:40,mix:{tf:25,combo:15,blank:5,aiu:5}},
 fire:{key,name:'火災保険単位',chapters:[3],mcN:20,pt:5,maxPt:100,passPt:70,timeMin:40}
}; UNIT_ORDER=['base','fire'];
```
- 章→単位の対応は logic.js 側で保持。**新アプリ(ANS-C01)は単位を1つ(例 `ans`: mcN:73, pt:配点, maxPt:1000, passPt:750, timeMin:170, chapters:[全章])に置換**し、`mix`は不要(無しなら章比例抽出)。スコアは `points = 正解数×pt`、`pass = points>=passPt`(ANSは100〜1000換算にするなら scoreExam を改修)。
- 章ロック: 単位内で連鎖。第1章は常に開放、第N章は第N-1章の章末テスト`passed`で開放。`settings.unlockAll`で全開放。
- 総仕上げ解放: 単位の全章の章末テスト合格(or unlockAll)。
- 章末テスト合格: 正答率 ≥ `settings.passRate`(既定0.7)。一度合格したら`passed`は維持(scoreは最大値保持)。
- 総仕上げ(`buildExam`): 章の`mc`のみから無作為抽出(章の問題数比例=最大剰余法`allocate`、mixがあれば形式別`sampleByType`)、シャッフル。不足時は重複させず`shortage`警告。固定模擬の問題は使わない。
- 固定模擬(`buildMockExam`): `data.mocks`の問題を**原本順・選択肢順そのまま**。章末/総仕上げ出題には使わない。
- 模擬開始パスワード: `MOCK_PASS_HASH`=SHA-256 hex(自前同期実装`sha256Hex`, crypto.subtle不使用)。画面上の制限のみ。新アプリは任意パスワードのハッシュに差し替え(or 機能ごと省略可)。
- `scoreExam`: answersは`{問題ID: 1始まり番号}`。byChapterキーは総仕上げ=問題IDの`c(\d+)-`の章no、模擬=`q.chapter`(分野名)。

## 4. データ形式（`window.DATA`）
```
DATA = { chapters:[Chapter], mocks:[Mock] }
Chapter = { no:int, title, headingCount:int, basePages:int(未使用メタ), lessons:[Lesson], ox:[Ox], mc:[Mc] }
Lesson  = { id:'c01-l01', title, sections:[見出し名...](未使用), html:'全文HTML'(未使用,pagesの連結), pages:[Page] }
Page    = { id:'c01-l01-p01', title, cont:bool(続きページ。未使用), html:'<p>..</p><table>..', oxIds:[Ox.id] }
Ox      = { id:'c01-ox-01', text, answer:bool, explain:'HTML', sec:'見出し名', lesson:'c01-l01' }
Mc(章末) = MockQ形式 ※id:'c01-ct-001' (章末テスト=章の全mc。chapterは分野名)
Mock    = { id:'m-base1', unit:'base', no:1, questions:[MockQ] }
MockQ   = { id:'m-base1-q01', chapter:'分野名', lead:'指示文', body:'本文(プレーン)', choices:[...], answer:1(1始まり), explain:'プレーン(改行可)', pages:'該当ページ(改行区切りプレーン)' }
```
- 規模: 章3(レッスン8/7/3、ページ57/49/64=計170、1レッスン3〜10p程度)、ox計478(章1:135/章2:166/章3:177)、章mc 69/66/68、模擬 base×3(50問)+fire×3(20問)。
- ページ内oxIdsは**0/4/5個**(文章が続くcont=trueページは0)。ox は `ox[].lesson` と `sec` でも紐付く。`lessonQs`は未使用で`page.oxIds`→`qById`が正。
- Ox(確認問題): ○×。`explain`はHTML(`<b class="key">`可)。
- MockQ形式3系統で`choices`により形式判定(`mockType`):
  - 正誤 `choices:["正","誤"]`、lead「…正しければ「正」…誤っていれば「誤」…」
  - ア〜ウ `choices:["ア","イ","ウ"]`、lead「次の記述のうち、誤っている(正しい)ものを１つ選び…」、body「ア．…\n\nイ．…\n\nウ．…」
  - 組合せ/空欄 `choices:["A","B","C","D"]`、body末尾に`\n\n【選択肢】\nＡ．…\nＢ．…`(全角記号)。lead に「空欄」を含めば blank、含まなければ combo(ア/イの正誤の組合せ)。
  - 本文/解説/選択肢は**プレーンテキスト**(`esc`＋`white-space:pre-wrap`で表示。HTMLタグ不可)。選択肢ボタンは記号のみ表示(番号なし)。
- ID規約: `cNN-lNN`(レッスン)、`-pNN`(ページ)、`cNN-ox-NNN`、`cNN-ct-NNN`、`m-<unit><n>-qNN`。`chapterOf(id)`は`/^c(\d+)-/`。
- 旧形式`mc`(stem/items/explain[]/tip。`body`が無い問題)もレンダラに実装済みだが現データでは未使用。

## 5. 進捗保存
- localStorage key `sonpo.progress.v2`（新アプリは別キー例 `ansc01.progress.v1`）。保存失敗/破損時は警告バナー、進捗なしで起動。
```js
{ version:1,
  position:null | {ch:int, lessonId:string, page:int},
  lessonsDone:[lessonId],
  quizResults:{ [qid]:{correct:bool, ts:number} },
  wrongLog:[qid],            // 不正解で追加、正解で削除。復習の出題元
  chapterTest:{ [chNo]:{score:0-1, passed:bool} },
  reports:[{id, memo, ts}],
  settings:{passRate:0.7, unlockAll:false} }
```
- `validate()`で型厳密検証。書出し=`sonpo-progress-YYYYMMDD.json`(Blob+a[download])、読込=`importProgress`(不正なら現状維持)、メモ書出し=`sonpo-reports-YYYYMMDD.json`。
- 位置更新: 「次へ」で次ページ、最終ページでlessonsDonePush→次の未完了レッスン先頭(なければchapterend)。目次閲覧(`browse`)は更新しない。
- 全問回答(章末/復習/総仕上げ/模擬/確認クイズ)は`recordAnswer`でquizResults/wrongLogを更新。

## 6. 赤字(重要)・ひっかけ表現
- 重要語: `<b class="key">語句</b>` → CSS `b.key{color:var(--key);font-weight:800}`、`--key:#d4141c`(赤)。表やリスト内でも使用。
- ひっかけ: `<b class="trap">ひっかけ</b>：説明` → `.trap{color:var(--trap);font-weight:700;background:#fff4e5;padding:0 3px;border-radius:3px}`、`--trap:#d96a00`(橙)。
- 現行は1ページあたりkey 2〜6個(平均4.9)。**新アプリは要件通り1ページ3〜5個に制限**(生成時に`class="key"`数を検証)。
- 使用タグ(ページhtml): `p, h4, h5, ul, li, table, tr, th, td, b` のみ。ページ内`h4`はページ見出しと重複するため基本`h5`中心。クラスは`key`/`trap`のみ。

## 7. 図の扱い
- 現行アプリに図・画像・SVGは**無い**(表`<table>`のみ)。`.lesson table`は`display:block; overflow-x:auto`。
- 新アプリで必要な追加（現行に無いため新規実装）: PlantUML構成図。方式案: ①事前にPlantUMLをSVG/PNG化し`docs/img/`に置いてページhtmlに`<img>`(要CSS `.lesson img{max-width:100%}`、alt必須)、または②`explain`/pagesにPlantUMLソースを保持しビルド時レンダ。模擬のexplainはプレーンテキスト扱いのため、図を載せるならMockQに`diagram:'img/xxx.svg'`等のフィールドを追加し`explainHtml('mock')`で`<img>`出力する改修が必要(esc済みテキストにはタグを入れられない)。

## 8. CSS要点（index.html `<style>`）
- 変数: `--bg:#f6f7f9 --card:#fff --fg:#1f2430 --mute:#667 --line:#dde1e8 --pri:#2557c9 --ok:#1a7f45 --ng:#c0262d --key:#d4141c --trap:#d96a00`
- body: `font:17px/1.8 -apple-system,"Hiragino Sans","Yu Gothic",Meiryo,sans-serif`; `#app{max-width:860px;margin:0 auto;padding:16px}`; viewport meta あり(モバイル前提)。
- 主要クラス: `.card`(白,border,radius10,padding14/18) `.warn`(黄) `.ok/.ng/.mute` `button`(青塗り, `.sub`=白抜き, `.small`) `.row`(flex wrap gap8) `.bar/.pbar`(進捗) `.chap`(行) `.tag(.done/.prog/.lock)` `.nav`(flex,ボタンflex:1) `.lesson`(overflow-wrap:anywhere; table block) `.choice(.right/.wrong/.sel)` `.qgrid/.qn(.ans/.flg/.cur)` `.explain`(#f3f6fc) `.pre`(pre-wrap) `.lead`(bold) `.toc`。h4は左青線(4px)。

## 9. JS要点（index.html インライン）
- 状態: `P`(進捗)、`view`(現在画面オブジェクト)、`go(v)`=view更新+render+scrollTop。`render()`は`#app.innerHTML`全置換、クリックは`#app`への**イベント委譲**(`data-act`/`data-*`で分岐のswitch)。
- 索引: `qById[id]={kind:'ox'|'mock'|'mc', q}`、`lessonById`、`chapterOfLesson`、`mockById`。
- XSS対策: 問題文/選択肢(プレーン)は`esc()`、ページhtml・ox.explain(HTML)はそのまま挿入(自作データ前提)。
- 確認クイズ(ox)は○×ボタン(幅48%)。章末/復習(run)は1問ごと即採点して解説表示。exam中は選択のみで採点せず、提出時`scoreExam`→結果で解説。
- タイマー: `setInterval 1s`、残5分未満で`.ng`、0で自動`submitExam`。

## 10. 新アプリ(ANS-C01)再現手順メモ
1. `sonpo/docs/{index.html,logic.js}`をコピーし、以下のみ改修: タイトル/文言、`KEY`、`UNITS`(単位1つ・73問・時間・合格点・`mix`削除)、`MOCK_PASS_HASH`、`mockType`/`sampleByType`のうち不要部分(ANSは4択/多肢選択のため`mcKind`分岐を整理)、図表示、配点換算。
2. 要件差分: ox=ページ2問まで、章末=10問まで、模擬=73問×4本(4本目のみ問題数が異なってよい=ユーザー許可、1問除外可)、全問に解説、赤字key=1ページ3〜5個、PlantUML構成図(模擬解説・講義)。
3. ANS-C01は選択肢が4択以上・複数選択(「2つ選べ」)があるため、MockQを `{id,chapter,lead,body,choices:[文],answer:int|[int],multi:bool,explain,pages,diagram?}` に拡張し、`gradeMc`を配列一致判定に、選択UIを複数選択に変更する必要あり(現行は単一選択・`answer`は整数のみ)。
4. `data.js`は`window.DATA={chapters:[],mocks:[]}`の1行JSONで生成(ビルドスクリプトで作成し、key数/ox数/章末数/解説有無/ID重複/answer範囲を検証)。
