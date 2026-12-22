'use strict';
// build.js / validate.js 共通: 入力JSONの読込と PlantUML URL エンコード
const fs = require('fs');
const path = require('path');
const zlib = require('zlib');

const WORK = __dirname;
const DOCS = path.join(WORK, '..', 'docs');
const PLANTUML_SVG = 'https://www.plantuml.com/plantuml/svg/';

// PlantUML 独自 base64 (0-9A-Za-z-_)
const ALPHA = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_';
function encode64(buf) {
  let out = '';
  for (let i = 0; i < buf.length; i += 3) {
    const b1 = buf[i], b2 = i + 1 < buf.length ? buf[i + 1] : 0, b3 = i + 2 < buf.length ? buf[i + 2] : 0;
    out += ALPHA[b1 >> 2] + ALPHA[((b1 & 3) << 4) | (b2 >> 4)] + ALPHA[((b2 & 15) << 2) | (b3 >> 6)] + ALPHA[b3 & 63];
  }
  return out;
}
// awslib の AWSEntity は補足(techn)が空でも "[]" を必ず描くため、空のときは行ごと出さない定義に差し替える。
// 画像URL側だけに入れるので、画面に出すソースと各問題の diagram は変わらない。
const AWS_COMMON = '!include <awslib/AWSCommon>\n';
const HIDE_EMPTY_TECHN = [
  '!unquoted procedure AWSEntity($alias, $label, $techn, $color, $sprite, $stereo)',
  '!$body = "==" + $label + "\\n" + $AWSImg($sprite)',
  '!if ($techn != "") && ($techn != " ")',
  '!$body = $body + "\\n//<size:12>[" + $techn + "]</size>//"',
  '!endif',
  'rectangle "$body" <<$stereo>> as $alias',
  '!endprocedure',
  ''
].join('\n');
function plantumlUrl(src) {
  const fixed = src.replace(AWS_COMMON, () => AWS_COMMON + HIDE_EMPTY_TECHN);
  return PLANTUML_SVG + encode64(zlib.deflateRawSync(Buffer.from(fixed, 'utf8'), { level: 9 }));
}

function readJson(f) { return JSON.parse(fs.readFileSync(f, 'utf8')); }

// 入力ファイルを集める。sample=true ならサンプルのみ、false なら本番(lecture-*.json / mock-*.json)のみ。
function loadSources(sample) {
  const dir = sample ? path.join(WORK, 'sample') : WORK;
  const files = fs.existsSync(dir) ? fs.readdirSync(dir).sort() : [];
  const lectures = files.filter(f => /^lecture-.+\.json$/.test(f));
  const mocks = files.filter(f => /^mock-.+\.json$/.test(f));
  const chapters = [], mockList = [], used = [];
  lectures.forEach(f => { used.push(f); (readJson(path.join(dir, f)).chapters || []).forEach(c => chapters.push(c)); });
  mocks.forEach(f => {
    used.push(f);
    const m = readJson(path.join(dir, f)).mock;
    if (m) mockList.push(m);
  });
  chapters.sort((a, b) => a.no - b.no);
  mockList.sort((a, b) => a.no - b.no);
  return { data: { chapters, mocks: mockList }, files: used };
}

// data.js を読む（window.DATA=...;）
function loadDataJs(file) {
  const src = fs.readFileSync(file, 'utf8');
  const sandbox = { window: {} };
  new Function('window', src)(sandbox.window);
  return sandbox.window.DATA;
}

module.exports = { WORK, DOCS, plantumlUrl, encode64, loadSources, loadDataJs, readJson };
