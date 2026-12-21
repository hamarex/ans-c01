#!/usr/bin/env node
'use strict';
// 使い方:
//   node work/build.js              work/lecture-*.json と work/mock-*.json を結合して docs/data.js を生成（未存在なら空）
//   node work/build.js --sample     work/sample/ のダミー(章1・問題数問)のみで docs/data.js を生成（動作確認用）
//   オプション: --out <path> 出力先変更 / --force 検証違反があっても出力 / --no-validate 検証しない
// diagram(PlantUMLソース)を持つ page / 問題には diagramUrl(plantuml.com の SVG URL)を付与する。
const fs = require('fs');
const path = require('path');
const { DOCS, loadSources, plantumlUrl } = require('./lib');
const { validateData, printReport } = require('./validate');

const args = process.argv.slice(2);
const has = f => args.includes(f);
const out = has('--out') ? path.resolve(args[args.indexOf('--out') + 1]) : path.join(DOCS, 'data.js');

const { data, files } = loadSources(has('--sample'));
if (!files.length) console.warn('入力ファイルがありません（空の data.js を出力します）');

function addUrl(o) { if (o && typeof o.diagram === 'string' && o.diagram.trim()) o.diagramUrl = plantumlUrl(o.diagram); }
data.chapters.forEach(c => {
  c.lessons.forEach(l => l.pages.forEach(addUrl));
  (c.mc || []).forEach(addUrl);
});
data.mocks.forEach(m => {
  if (!m.unit) m.unit = 'ans';
  if (!m.id) m.id = 'm-ans' + m.no;
  m.questions.forEach(addUrl);
});

if (!has('--no-validate')) {
  const r = validateData(data, { sample: has('--sample') });
  printReport(r);
  if (r.errors.length && !has('--force')) { console.error('検証エラーのため出力しません（--force で強制）'); process.exit(1); }
}

fs.mkdirSync(path.dirname(out), { recursive: true });
fs.writeFileSync(out, 'window.DATA=' + JSON.stringify(data) + ';\n');
const nq = data.chapters.reduce((n, c) => n + (c.mc || []).length, 0);
console.log('wrote ' + out + ' : chapters=' + data.chapters.length + ' chapterMc=' + nq + ' mocks=' + data.mocks.length + ' (' + files.join(', ') + ')');
