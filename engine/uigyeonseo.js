// 의견서 도우미 — 5문단 초안 · 금지 표현 검사·치환 엔진 (순수 함수, 외부 호출 0)
(function (g) {
  'use strict';

  function norm(s) { return String(s == null ? '' : s); }

  function sortedLexicon(data) {
    return data.forbidden.slice().sort(function (a, b) { return b.w.length - a.w.length; });
  }

  // 금지 표현 검사 — 나타난 표현과 대체 표현을 돌려준다
  function checkForbidden(data, text) {
    var t = norm(text), hits = [];
    if (!t) return hits;
    var lex = sortedLexicon(data);
    for (var i = 0; i < lex.length; i++) {
      var w = lex[i].w;
      var n = t.split(w).length - 1;
      if (n > 0) hits.push({ w: w, alt: lex[i].alt, count: n });
    }
    return hits;
  }

  // 감정적·낙인 표현을 중립 표현으로 바꾼다. 바꾼 뒤 다시 검사해 0건일 때까지 반복(최대 3회)
  function sanitize(data, text) {
    var t = norm(text), changed = [];
    var lex = sortedLexicon(data);
    for (var pass = 0; pass < 3; pass++) {
      var any = false;
      for (var i = 0; i < lex.length; i++) {
        var w = lex[i].w;
        if (t.indexOf(w) >= 0) {
          var n = t.split(w).length - 1;
          t = t.split(w).join(lex[i].alt);
          changed.push({ w: w, alt: lex[i].alt, count: n });
          any = true;
        }
      }
      if (!any) break;
    }
    return { text: t, changed: changed, residual: checkForbidden(data, t) };
  }

  function findType(data, id) {
    for (var i = 0; i < data.types.length; i++) if (data.types[i].id === id) return data.types[i];
    return data.types[data.types.length - 1];
  }

  function missingFields(input) {
    var need = ['date', 'time', 'place', 'facts', 'regulation', 'action', 'prevention'];
    var miss = [];
    for (var i = 0; i < need.length; i++) if (!norm(input[need[i]]).trim()) miss.push(need[i]);
    return miss;
  }

  // 5문단 의견서 초안
  function compose(data, input) {
    var type = findType(data, input.type);
    var regulation = norm(input.regulation).trim() || type.article;
    var rule = type.rule;
    var facts = sanitize(data, input.facts);
    var action = sanitize(data, input.action);
    var prevention = sanitize(data, input.prevention);
    var place = sanitize(data, input.place);
    var date = norm(input.date).trim();
    var time = norm(input.time).trim();

    var p1 = (date && time && place.text.trim()) ? (date + ' ' + time + '경 ' + place.text + '에서 ' + type.label + ' 관련 사안이 발생하였다. 담임교사는 학생 A의 진술과 현장 확인을 바탕으로 사실관계를 정리하고 이 의견서를 작성한다.').replace(/\s+/g, ' ').trim() : '';
    var p2 = facts.text.trim() ? '담임교사가 확인한 사실 경위는 다음과 같다. ' + facts.text.trim() : '';
    var p3 = '학생 A의 행동은 ' + regulation + '에 해당할 수 있다. ' + rule + ' 규정 적용과 징계 여부는 학교생활규정과 학생선도위원회 심의를 거쳐 최종 판단하며, 이 의견서는 그 판단을 대신하지 않는다.';
    var p4 = action.text.trim() ? '담임교사는 ' + action.text.trim() : '';
    var p5 = prevention.text.trim() ? prevention.text.trim() + ' 담임교사는 학생 A의 출결과 학교생활을 관찰하고, 필요할 때 상담교사·보건교사·학생부와 연계해 지원을 이어 갈 계획이다.' : '';
    var texts = [p1, p2, p3, p4, p5];
    var paragraphs = texts.map(function (t, i) { return { no: i + 1, title: data.paragraphTitles[i], text: t, blank: t === '' }; });
    var allText = paragraphs.map(function (p) { return p.text; }).join('\n');
    var changedMap = {};
    [facts, action, prevention, place].forEach(function (r) {
      r.changed.forEach(function (c) { changedMap[c.w] = c.alt; });
    });
    var changed = Object.keys(changedMap).map(function (k) { return { w: k, alt: changedMap[k] }; });
    return {
      paragraphs: paragraphs,
      changed: changed,
      rawHits: checkForbidden(data, [input.facts, input.action, input.prevention, input.place].join(' ')),
      residual: checkForbidden(data, allText),
      missing: missingFields(input),
      stats: { chars: paragraphs.map(function (p) { return p.text.length; }), total: paragraphs.reduce(function (n, p) { return n + p.text.length; }, 0) }
    };
  }

  // 단순 Baseline: 현장 메모를 그대로 3문단(사안 개요·사실 경위·조치 내용) 양식에 붙이고 규정·재발 방지 문단이 없다
  function baselineCompose(data, input) {
    var type = findType(data, input.type);
    var facts = norm(input.facts), action = norm(input.action);
    var paragraphs = [
      { no: 1, title: '사안 개요', text: (norm(input.date) + ' ' + norm(input.time) + ' ' + norm(input.place) + ' ' + type.label + ': ' + facts).trim() },
      { no: 2, title: '사실 경위', text: facts.trim() },
      { no: 3, title: '조치 내용', text: action.trim() }
    ];
    return { paragraphs: paragraphs, residual: checkForbidden(data, paragraphs.map(function (p) { return p.text; }).join('\n')) };
  }

  var REQUIRED_TITLES = ['사안 개요', '사실 경위', '관련 규정', '조치 내용', '재발 방지 및 지도 계획'];
  function missingParagraphs(paragraphs) {
    var titles = paragraphs.map(function (p) { return p.title; });
    return REQUIRED_TITLES.filter(function (t) { return titles.indexOf(t) < 0; });
  }

  // 시간 모델(내부): Baseline = 처음부터 쓰기 40분, 앱 = 사례 입력·확인 120초 + 5문단 검토 5×20초 + 출력 30초
  var TIME_MODEL = { baselineSeconds: 2400, inputSec: 120, reviewEachSec: 20, reviewCount: 5, exportSec: 30 };
  function estimateSeconds(system) {
    if (system === 'baseline') return TIME_MODEL.baselineSeconds;
    return TIME_MODEL.inputSec + TIME_MODEL.reviewCount * TIME_MODEL.reviewEachSec + TIME_MODEL.exportSec;
  }

  var ENGINE = {
    checkForbidden: checkForbidden, sanitize: sanitize, compose: compose, baselineCompose: baselineCompose,
    missingFields: missingFields, missingParagraphs: missingParagraphs, findType: findType,
    estimateSeconds: estimateSeconds, TIME_MODEL: TIME_MODEL, REQUIRED_TITLES: REQUIRED_TITLES
  };
  g.UIGYEONSEO_ENGINE = ENGINE;
  if (typeof module !== 'undefined' && module.exports) module.exports = ENGINE;
})(typeof globalThis !== 'undefined' ? globalThis : this);
