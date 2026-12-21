(function (root) {
  'use strict';

  var KEY = 'ansc01.progress.v1';
  // 試験単位は1つ。ANS-C01 は 73問・170分・100〜1000点スケールで 750点以上合格。
  // 本アプリでは 点数 = 正答率×1000 の単純換算とする（73問なら正答率75%が目安）。
  // chapters は章noの上限用（章ロックは「章no-1の章末テスト合格」で連鎖するため、章数はデータ側で決まる）。
  var UNITS = {
    ans: { key: 'ans', name: 'ANS-C01', fullName: 'AWS Certified Advanced Networking - Specialty', mcN: 73, maxPt: 1000, passPt: 750, timeMin: 170 }
  };
  var UNIT_ORDER = ['ans'];

  function unitOfChapter() { return UNITS.ans; }
  // 単位に属する章 = データ内の全章（章no昇順）
  function unitChapters(data) {
    return data.chapters.slice().sort(function (a, b) { return a.no - b.no; });
  }

  // 1始まり整数の配列に正規化（単一選択でも配列。旧形式の整数も許容）
  function toArr(a) {
    if (a === null || a === undefined) return [];
    return (Array.isArray(a) ? a : [a]).slice().sort(function (x, y) { return x - y; });
  }
  // 問題の必要選択数（multi 未指定・1 は単一選択）
  function selCount(q) { return q.multi && q.multi > 1 ? q.multi : 1; }
  function isMulti(q) { return selCount(q) > 1; }

  function gradeOx(q, ans) { return { correct: ans === q.answer }; }
  // 完全一致のみ正解（部分点なし）
  function gradeMc(q, ans) {
    var a = toArr(ans), c = toArr(q.answer);
    return { correct: a.length > 0 && a.length === c.length && a.every(function (v, i) { return v === c[i]; }) };
  }
  // 章末テスト・模擬試験とも同じ形式（lead/body/choices/answer[]/multi/explain/pages/diagram）
  function mcKind() { return 'mock'; }

  function emptyProgress() {
    return {
      version: 1,
      position: null,
      lessonsDone: [],
      quizResults: {},
      wrongLog: [],
      chapterTest: {},
      reports: [],
      settings: { passRate: 0.7, unlockAll: false }
    };
  }

  function isObj(x) { return x !== null && typeof x === 'object' && !Array.isArray(x); }
  function isStrArr(x) { return Array.isArray(x) && x.every(function (s) { return typeof s === 'string'; }); }
  function isNum(x) { return typeof x === 'number' && isFinite(x); }

  // 不正なら理由の文字列、正しければ null
  function validate(p) {
    if (!isObj(p)) return '進捗ファイルの形式が正しくありません';
    if (p.version !== 1) return '対応していないバージョンです';
    if (p.position !== null && !(isObj(p.position) && isNum(p.position.ch) && typeof p.position.lessonId === 'string' &&
      (p.position.page === undefined || (typeof p.position.page === 'number' && isFinite(p.position.page) && p.position.page >= 0 && Math.floor(p.position.page) === p.position.page)))) return 'position が不正です';
    if (!isStrArr(p.lessonsDone)) return 'lessonsDone が不正です';
    if (!isObj(p.quizResults) || !Object.keys(p.quizResults).every(function (k) {
      var r = p.quizResults[k]; return isObj(r) && typeof r.correct === 'boolean' && isNum(r.ts);
    })) return 'quizResults が不正です';
    if (!isStrArr(p.wrongLog)) return 'wrongLog が不正です';
    if (!isObj(p.chapterTest) || !Object.keys(p.chapterTest).every(function (k) {
      var r = p.chapterTest[k]; return isObj(r) && isNum(r.score) && typeof r.passed === 'boolean';
    })) return 'chapterTest が不正です';
    if (!Array.isArray(p.reports) || !p.reports.every(function (r) {
      return isObj(r) && typeof r.id === 'string' && typeof r.memo === 'string';
    })) return 'reports が不正です';
    if (!isObj(p.settings) || !isNum(p.settings.passRate) || typeof p.settings.unlockAll !== 'boolean') return 'settings が不正です';
    return null;
  }

  function loadProgress(storage) {
    var raw;
    try { raw = storage.getItem(KEY); } catch (e) { return { progress: emptyProgress(), ok: false }; }
    if (raw === null || raw === undefined) return { progress: emptyProgress(), ok: true };
    try {
      var p = JSON.parse(raw);
      if (validate(p) === null) return { progress: p, ok: true };
    } catch (e) { /* 壊れたJSON */ }
    return { progress: emptyProgress(), ok: false };
  }

  function saveProgress(storage, p) {
    try { storage.setItem(KEY, JSON.stringify(p)); return true; } catch (e) { return false; }
  }

  function importProgress(json, current) {
    var p;
    try { p = JSON.parse(json); } catch (e) { return { progress: current, error: 'JSONとして読めませんでした' }; }
    var err = validate(p);
    if (err) return { progress: current, error: err };
    return { progress: p, error: null };
  }

  // 章ロックは連鎖：第1章は常に開放、第N章は第N-1章の章末テスト合格で開放。
  function isChapterUnlocked(p, no) {
    if (p.settings.unlockAll) return true;
    if (no <= 1) return true;
    var t = p.chapterTest[no - 1];
    return !!(t && t.passed);
  }

  // 総仕上げ解放：データに存在する全章の章末テスト合格
  function examUnlocked(p, data, unitKey) {
    if (p.settings.unlockAll) return true;
    var cs = unitChapters(data, unitKey);
    return cs.length > 0 && cs.every(function (c) { var t = p.chapterTest[c.no]; return !!(t && t.passed); });
  }

  // 章ごとの問題数に比例した配分（最大剰余法、各章の問題数が上限）
  function allocate(sizes, n) {
    var total = sizes.reduce(function (a, b) { return a + b; }, 0);
    n = Math.min(n, total);
    var alloc = sizes.map(function (s) { return total ? Math.min(s, Math.floor(s * n / total)) : 0; });
    var left = n - alloc.reduce(function (a, b) { return a + b; }, 0);
    var order = sizes.map(function (s, i) { return i; }).sort(function (a, b) {
      return (sizes[b] * n / total - alloc[b]) - (sizes[a] * n / total - alloc[a]);
    });
    while (left > 0) {
      var moved = false;
      for (var k = 0; k < order.length && left > 0; k++) {
        var i = order[k];
        if (alloc[i] < sizes[i]) { alloc[i]++; left--; moved = true; }
      }
      if (!moved) break;
    }
    return alloc;
  }

  function sample(arr, k, rng) {
    var a = arr.slice();
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(rng() * (i + 1));
      var t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a.slice(0, k);
  }

  // 全章の問題(chapters[].mc)のみから章比例で無作為抽出。不足時は重複させず全問を使い shortage に不足数を返す。
  function buildExam(data, unitKey, rng) {
    rng = rng || Math.random;
    var u = UNITS[unitKey];
    if (!u) throw new Error('unknown unit: ' + unitKey);
    var chs = unitChapters(data, unitKey);
    var out = [];
    var alloc = allocate(chs.map(function (c) { return c.mc.length; }), u.mcN);
    chs.forEach(function (c, i) { out = out.concat(sample(c.mc, alloc[i], rng)); });
    out = sample(out, out.length, rng);
    return { unit: u.key, mc: out, requested: u.mcN, shortage: u.mcN - out.length };
  }

  // 模擬試験（固定問題。data.mocks）。章の問題とは別に持ち、総仕上げ・章末テストの出題には使わない。
  function unitMocks(data, unitKey) {
    return (data.mocks || []).filter(function (m) { return m.unit === unitKey; }).sort(function (a, b) { return a.no - b.no; });
  }
  // 出題順・選択肢順は原本どおり（シャッフルしない）。問題数は実データ（4本目のみ72問）
  function buildMockExam(data, mockId) {
    var m = (data.mocks || []).filter(function (x) { return x.id === mockId; })[0];
    if (!m) throw new Error('unknown mock: ' + mockId);
    return { unit: m.unit, mockId: m.id, mockNo: m.no, mc: m.questions.slice(), requested: m.questions.length, shortage: 0 };
  }

  function chapterOf(id) {
    var m = /^c(\d+)-/.exec(id);
    return m ? parseInt(m[1], 10) : 0;
  }

  // answers: { [問題ID]: 1始まりの番号の配列 }（旧形式の整数も可）。キーが無い・空配列は未回答で0点。
  // 点数 = 正解数/出題数 ×1000（四捨五入）。byChapter のキーは、総仕上げは章no、模擬試験は問題の分野名（q.chapter）。
  function scoreExam(exam, answers) {
    answers = answers || {};
    var u = UNITS[exam.unit], correct = 0, byChapter = {};
    exam.mc.forEach(function (q) {
      var ch = exam.mockId ? q.chapter : chapterOf(q.id);
      var b = byChapter[ch] || (byChapter[ch] = { correct: 0, total: 0 });
      b.total++;
      if (Object.prototype.hasOwnProperty.call(answers, q.id) && gradeMc(q, answers[q.id]).correct) { b.correct++; correct++; }
    });
    var total = exam.mc.length;
    var points = total ? Math.round(correct * u.maxPt / total) : 0;
    return { points: points, max: u.maxPt, pass: points >= u.passPt, passPt: u.passPt, correct: correct, total: total, byChapter: byChapter };
  }

  var api = {
    UNITS: UNITS, UNIT_ORDER: UNIT_ORDER, unitOfChapter: unitOfChapter, unitChapters: unitChapters,
    STORAGE_KEY: KEY,
    toArr: toArr, selCount: selCount, isMulti: isMulti,
    gradeOx: gradeOx, gradeMc: gradeMc, mcKind: mcKind,
    emptyProgress: emptyProgress, loadProgress: loadProgress, saveProgress: saveProgress, importProgress: importProgress,
    isChapterUnlocked: isChapterUnlocked, examUnlocked: examUnlocked,
    buildExam: buildExam, scoreExam: scoreExam,
    unitMocks: unitMocks, buildMockExam: buildMockExam
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.Logic = api;
})(typeof window !== 'undefined' ? window : globalThis);
