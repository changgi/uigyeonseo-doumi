// 의견서 도우미 — 화면 조작. 데이터(data/rules.js)와 엔진(engine/uigyeonseo.js)만 쓴다(외부 요청 0).
(function () {
  'use strict';
  var DATA = window.UIGYEONSEO_DATA;
  var ENG = window.UIGYEONSEO_ENGINE;
  if (!DATA || !ENG) return;
  var $ = function (id) { return document.getElementById(id); };

  var F = { type: $('type'), date: $('date'), time: $('time'), place: $('place'), facts: $('facts'),
            regulation: $('regulation'), action: $('action'), prevention: $('prevention') };

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  DATA.types.forEach(function (t) {
    var op = document.createElement('option');
    op.value = t.id; op.textContent = t.label;
    F.type.appendChild(op);
  });

  function readInput() {
    return { type: F.type.value, date: F.date.value, time: F.time.value, place: F.place.value,
             facts: F.facts.value, regulation: F.regulation.value, action: F.action.value, prevention: F.prevention.value };
  }

  function render() {
    var input = readInput();
    var res = ENG.compose(DATA, input);

    var panel = $('check-panel');
    panel.textContent = '';
    panel.className = 'check-panel ' + (res.rawHits.length ? 'bad' : 'ok');
    if (res.rawHits.length) {
      panel.appendChild(el('p', null, '금지 표현 ' + res.rawHits.length + '개를 찾았습니다 — 초안에서는 중립 표현으로 바꿨습니다.'));
      var ul = el('ul');
      res.rawHits.forEach(function (h) {
        var li = el('li');
        li.appendChild(el('span', 'swap', '‘' + h.w + '’ ×' + h.count));
        li.appendChild(document.createTextNode(' → ' + h.alt));
        ul.appendChild(li);
      });
      panel.appendChild(ul);
    } else {
      panel.appendChild(el('p', null, '금지 표현이 없습니다. 감정적·낙인 표현이 보이지 않습니다.'));
    }
    if (res.missing.length) {
      panel.appendChild(el('p', null, '빠진 입력: ' + res.missing.join(', ') + ' — 빈 칸은 초안이 비어 보입니다.'));
    }

    var ol = $('paras'); ol.textContent = '';
    res.paragraphs.forEach(function (p) {
      var li = el('li', 'para' + (p.blank ? ' missing' : ''));
      var head = el('div', 'para-head');
      head.appendChild(el('span', 'para-no', String(p.no)));
      head.appendChild(el('h4', 'para-title', p.title));
      head.appendChild(el('span', 'para-chars', p.text.length + '자'));
      li.appendChild(head);
      li.appendChild(el('p', 'para-text', p.text || '（입력이 비어 이 문단이 비었습니다）'));
      ol.appendChild(li);
    });

    $('disclaimer').textContent = DATA.meta.disclaimer;
  }

  function applyCase(i) {
    var c = DATA.cases[i];
    if (!c) return;
    F.type.value = c.input.type;
    F.date.value = c.input.date;
    F.time.value = c.input.time;
    F.place.value = c.input.place;
    F.facts.value = c.input.facts;
    F.regulation.value = c.input.regulation;
    F.action.value = c.input.action;
    F.prevention.value = c.input.prevention;
    var btns = document.querySelectorAll('.btn-case');
    for (var k = 0; k < btns.length; k++) btns[k].setAttribute('aria-pressed', k === i ? 'true' : 'false');
    render();
  }

  function clearAll() {
    ['place', 'facts', 'action', 'prevention'].forEach(function (k) { F[k].value = ''; });
    F.regulation.value = ENG.findType(DATA, F.type.value).article;
    var btns = document.querySelectorAll('.btn-case');
    for (var k = 0; k < btns.length; k++) btns[k].setAttribute('aria-pressed', 'false');
    render();
  }

  function fullText() {
    var res = ENG.compose(DATA, readInput());
    return res.paragraphs.map(function (p) { return p.no + '. ' + p.title + '\n' + p.text; }).join('\n\n');
  }

  document.querySelectorAll('.btn-case').forEach(function (b) {
    b.addEventListener('click', function () { applyCase(Number(b.getAttribute('data-case'))); });
  });
  Object.keys(F).forEach(function (k) {
    F[k].addEventListener('input', render);
    F[k].addEventListener('change', function () {
      if (k === 'type') F.regulation.value = ENG.findType(DATA, F.type.value).article;
      render();
    });
  });
  $('form').addEventListener('submit', function (e) { e.preventDefault(); });
  $('print').addEventListener('click', function () { window.print(); });
  $('clear').addEventListener('click', clearAll);
  $('copy').addEventListener('click', function () {
    var btn = $('copy');
    var done = function (ok) { btn.textContent = ok ? '복사됨' : '복사 실패 — 직접 선택해 복사하세요'; setTimeout(function () { btn.textContent = '전체 복사'; }, 1800); };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(fullText()).then(function () { done(true); }, function () { done(false); });
    } else { done(false); }
  });

  var linksUl = $('links'); linksUl.textContent = '';
  DATA.links.forEach(function (l) {
    var li = el('li');
    var a = el('a', null, l.label);
    a.href = l.url; a.target = '_blank'; a.rel = 'noopener noreferrer';
    li.appendChild(a); linksUl.appendChild(li);
  });

  applyCase(0);
})();
