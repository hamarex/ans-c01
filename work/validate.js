#!/usr/bin/env node
'use strict';
// 使い方:
//   node work/validate.js              work/lecture-*.json, mock-*.json を検査
//   node work/validate.js --sample     work/sample/ を検査
//   node work/validate.js --data [path] 生成済み data.js を検査（既定 docs/data.js）
// 違反は一覧出力し、ERROR があれば終了コード1。
const path = require('path');
const { DOCS, loadSources, loadDataJs } = require('./lib');

const RULES = { keyMin: 3, keyMax: 5, oxPerPage: 2, mcPerChapter: 10, mockN: [73, 73, 73, 72] };
const ALLOWED_TAGS = new Set(['p', 'h4', 'h5', 'ul', 'ol', 'li', 'table', 'thead', 'tbody', 'tr', 'th', 'td', 'b', 'br', 'code']);

function checkQuestion(q, where, E) {
  const need = q.multi && q.multi > 1 ? q.multi : 1;
  if (!Array.isArray(q.answer) || !q.answer.length || !q.answer.every(n => Number.isInteger(n))) E.push(where + ' answer は1始まり整数の配列');
  else {
    if (!Array.isArray(q.choices) || q.answer.some(n => n < 1 || n > q.choices.length)) E.push(where + ' answer が選択肢範囲外');
    if (new Set(q.answer).size !== q.answer.length) E.push(where + ' answer に重複');
    if (q.answer.length !== need) E.push(where + ' answer 個数(' + q.answer.length + ')と multi(' + (q.multi || '未指定') + ')が不一致');
  }
  if (q.multi !== undefined && !(Number.isInteger(q.multi) && q.multi >= 1)) E.push(where + ' multi は1以上の整数');
  if (!Array.isArray(q.choices) || q.choices.length < 2) E.push(where + ' choices 不足');
  if (typeof q.body !== 'string' || !q.body.trim()) E.push(where + ' body が空');
  if (typeof q.explain !== 'string' || !q.explain.trim()) E.push(where + ' explain(解説)が空');
  checkDiagram(q, where, E);
}
function checkDiagram(o, where, E) {
  if (o.diagram === undefined) return;
  const d = o.diagram;
  if (typeof d !== 'string' || !/^\s*@startuml/.test(d) || !/@enduml\s*$/.test(d)) E.push(where + ' diagram は @startuml〜@enduml の文字列');
}

function validateData(data, opts) {
  opts = opts || {};
  const E = [], W = [], ids = new Map();
  const dup = (id, where) => { if (ids.has(id)) E.push(where + ' ID重複: ' + id + '（' + ids.get(id) + '）'); else ids.set(id, where); };
  const chNos = new Set();
  (data.chapters || []).forEach(c => {
    const cw = '第' + c.no + '章';
    if (chNos.has(c.no)) E.push(cw + ' 章no重複'); chNos.add(c.no);
    const ox = new Map((c.ox || []).map(o => [o.id, o]));
    (c.ox || []).forEach(o => {
      const w = cw + ' ox ' + o.id; dup(o.id, w);
      if (typeof o.answer !== 'boolean') E.push(w + ' answer は boolean');
      if (!o.explain || !String(o.explain).trim()) E.push(w + ' explain(解説)が空');
      if (!o.text) E.push(w + ' text が空');
    });
    const refd = new Set();
    (c.lessons || []).forEach(l => {
      dup(l.id, cw + ' lesson');
      (l.pages || []).forEach(p => {
        const w = cw + ' ' + p.id + '「' + p.title + '」'; dup(p.id, w);
        const keys = (p.html.match(/<b class="key">/g) || []).length;
        if (keys < RULES.keyMin || keys > RULES.keyMax) E.push(w + ' 赤字(key)=' + keys + '個（' + RULES.keyMin + '〜' + RULES.keyMax + '）');
        const oids = p.oxIds || [];
        if (oids.length > RULES.oxPerPage) E.push(w + ' 確認問題=' + oids.length + '問（最大' + RULES.oxPerPage + '）');
        oids.forEach(i => { if (!ox.has(i)) E.push(w + ' oxIds 参照先なし: ' + i); refd.add(i); });
        const bad = new Set(); let m; const re = /<\/?([a-zA-Z0-9]+)/g;
        while ((m = re.exec(p.html))) if (!ALLOWED_TAGS.has(m[1].toLowerCase())) bad.add(m[1]);
        if (bad.size) W.push(w + ' 想定外タグ: ' + [...bad].join(','));
        checkDiagram(p, w, E);
      });
    });
    ox.forEach((o, id) => { if (!refd.has(id)) W.push(cw + ' ox ' + id + ' はどのページからも参照されていません'); });
    const mc = c.mc || [];
    if (mc.length > RULES.mcPerChapter) E.push(cw + ' 章末問題=' + mc.length + '問（最大' + RULES.mcPerChapter + '）');
    mc.forEach(q => { const w = cw + ' 章末 ' + q.id; dup(q.id, w); checkQuestion(q, w, E); });
  });
  (data.mocks || []).forEach(m => {
    const mw = '模擬' + m.no, want = RULES.mockN[m.no - 1] || RULES.mockN[0];
    dup(m.id, mw);
    if (!opts.sample && m.questions.length !== want) E.push(mw + ' 問題数=' + m.questions.length + '（期待 ' + want + '）');
    m.questions.forEach((q, i) => { const w = mw + ' ' + q.id; dup(q.id, w); checkQuestion(q, w, E); if (!q.chapter) E.push(w + ' chapter(分野名)が空'); });
  });
  return { errors: E, warnings: W };
}

function printReport(r) {
  r.errors.forEach(e => console.log('ERROR ' + e));
  r.warnings.forEach(w => console.log('WARN  ' + w));
  console.log('validate: ERROR ' + r.errors.length + ' / WARN ' + r.warnings.length);
}

module.exports = { validateData, printReport, RULES };

if (require.main === module) {
  const a = process.argv.slice(2);
  let data;
  if (a.includes('--data')) { const f = a[a.indexOf('--data') + 1]; data = loadDataJs(f && !f.startsWith('--') ? path.resolve(f) : path.join(DOCS, 'data.js')); }
  else data = loadSources(a.includes('--sample')).data;
  const r = validateData(data, { sample: a.includes('--sample') });
  printReport(r);
  process.exit(r.errors.length ? 1 : 0);
}
