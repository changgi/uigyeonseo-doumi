#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""make_screenshots.py — 실제 Chromium(Playwright)으로 화면을 찍고 390px 넘침·콘솔 오류를 잰다."""
import argparse
import json
import pathlib
import sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOTS = ROOT / 'docs' / 'screenshots'

OG_HTML = """<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0}
body{width:1200px;height:630px;background:#f2f6fc;font-family:"Apple SD Gothic Neo","Noto Sans KR",system-ui,sans-serif;color:#14213a;display:flex;flex-direction:column;justify-content:space-between;padding:64px 72px;border-left:24px solid #1d4ed8}
.k{font-size:28px;font-weight:600;color:#1d4ed8}
h1{font-size:84px;line-height:1.12;letter-spacing:-0.02em;max-width:980px}
.n{font-size:50px;font-weight:700;color:#1d4ed8}
.s{font-size:30px;color:#46587a}
.u{font-size:26px;color:#46587a;border-top:2px solid #ccd9ec;padding-top:20px}
</style></head><body>
<div><p class="k">의견서 도우미 · 타산지석 6호</p><h1>선생님의 40분 의견서, 5분에</h1></div>
<div><p class="n">40.0분 → 4.2분 · 5문단 · 금지 표현 0</p><p class="s">사실·날짜·조항·조치 → 5문단 초안 — “말썽·상습”은 중립 표현으로. 법적·징계 판단 아님</p></div>
<p class="u">changgi.github.io/uigyeonseo-doumi</p>
</body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--live', default='')
    args = ap.parse_args()
    base = args.live.rstrip('/') + '/' if args.live else 'file://' + str(ROOT / 'index.html')
    SHOTS.mkdir(parents=True, exist_ok=True)
    res = {'base': base, 'checks': []}

    def note(name, ok, detail):
        res['checks'].append({'name': name, 'ok': bool(ok), 'detail': detail})
        print(('PASS ' if ok else 'FAIL ') + name + ' — ' + str(detail))

    with sync_playwright() as p:
        b = p.chromium.launch(args=['--disable-gpu'])
        og = b.new_page(viewport={'width': 1200, 'height': 630})
        og.set_content(OG_HTML)
        og.screenshot(path=str(SHOTS / 'og.png'))
        og.close()

        pg = b.new_page(viewport={'width': 1440, 'height': 900})
        errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(base, wait_until='load')
        pg.wait_for_timeout(400)
        note('desktop console errors 0', len(errs) == 0, errs[:3])
        note('기본 사례 1 → 5문단', pg.locator('#paras .para').count() == 5, pg.locator('#paras .para').count())
        panel = pg.locator('#check-panel').inner_text()
        note('사례 1 금지 표현 1개(말썽) 탐지 → 중립 치환 안내', '말썽' in panel and '지도가 필요한 행동' in panel, panel.replace('\n', ' / ')[:120])
        p2 = pg.locator('#paras .para').nth(1).inner_text()
        note('초안 사실 경위에 말썽 없음(치환됨)', '말썽' not in p2 and '지도가 필요한 행동' in p2, p2[:80])
        pg.screenshot(path=str(SHOTS / '01-desktop-top.png'))
        pg.screenshot(path=str(SHOTS / '02-desktop-full.png'), full_page=True)

        pg.get_by_role('button', name='사례 3 · 친구에게 욕설').click()
        pg.wait_for_timeout(200)
        panel = pg.locator('#check-panel').inner_text()
        note('사례 3 → 금지 표현 2개(양아치·문제아)', '양아치' in panel and '문제아' in panel and pg.locator('#check-panel.bad').count() == 1, panel.replace('\n', ' / ')[:140])
        body = pg.locator('#paras').inner_text()
        note('초안에 양아치·문제아 없음(치환)', ('양아치' not in body) and ('문제아' not in body) and ('거친 말' in body) and ('지도가 필요한 학생' in body), '')
        pg.locator('#demo').scroll_into_view_if_needed()
        pg.wait_for_timeout(200)
        pg.screenshot(path=str(SHOTS / '03-demo-case3.png'))

        pg.get_by_role('button', name='비우기').click()
        pg.wait_for_timeout(200)
        note('비우기 → 빈칸 문단 4개(규정 문단은 유형 규정으로 채워짐) · 금지 표현 없음', pg.locator('#paras .para.missing').count() == 4 and pg.locator('#check-panel.ok').count() == 1,
             [pg.locator('#paras .para.missing').count(), pg.locator('#check-panel.ok').count()])
        pg.fill('#facts', '학생 A가 상습 결석을 하였고 말썽을 부렸다고 한다.')
        pg.fill('#action', '학생 A와 면담을 실시하였다.')
        pg.fill('#prevention', '매일 출결을 확인할 계획이다.')
        pg.fill('#place', '1학년 교실')
        pg.fill('#time', '09:00')
        pg.fill('#date', '2026-12-01')
        pg.wait_for_timeout(300)
        panel = pg.locator('#check-panel').inner_text()
        note('직접 입력(상습·말썽) → 탐지 + 치환', '상습' in panel and '여러 차례' in panel and '말썽' in panel, panel.replace('\n', ' / ')[:120])
        pg.screenshot(path=str(SHOTS / '04-demo-typed.png'))
        pg.close()

        m = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
        merrs = []
        m.on('console', lambda x: merrs.append(x.text) if x.type == 'error' else None)
        m.on('pageerror', lambda e: merrs.append(str(e)))
        m.goto(base, wait_until='load')
        m.wait_for_timeout(400)
        sw = m.evaluate('document.documentElement.scrollWidth'); iw = m.evaluate('window.innerWidth')
        note('390px 가로 넘침 0px', sw <= iw, {'scrollWidth': sw, 'innerWidth': iw})
        note('mobile console errors 0', len(merrs) == 0, merrs[:3])
        small = m.evaluate("""Array.from(document.querySelectorAll('button, a, select, input, textarea')).filter(function(e){var r=e.getBoundingClientRect(); return r.width>0 && (r.height<44 || r.width<44);}).slice(0,5).map(function(e){return (e.textContent||e.id).trim().slice(0,20)+':'+Math.round(e.getBoundingClientRect().height);})""")  # nextsast:ignore ULTRA-XPATH-001 — Playwright DOM 터치 타깃 크기 측정(사용자 입력·XPath 아님)
        note('터치 타깃 ≥44px (mobile)', len(small) == 0, small)
        m.screenshot(path=str(SHOTS / '05-mobile-390-top.png'))
        m.screenshot(path=str(SHOTS / '06-mobile-390-full.png'), full_page=True)
        m.locator('#demo').scroll_into_view_if_needed()
        m.wait_for_timeout(200)
        m.screenshot(path=str(SHOTS / '07-mobile-390-demo.png'))
        m.close()

        pr = b.new_page(viewport={'width': 794, 'height': 1123})
        pr.goto(base, wait_until='load')
        pr.wait_for_timeout(300)
        pr.emulate_media(media='print')
        pr.screenshot(path=str(SHOTS / '08-print-a4.png'), full_page=True)
        pr.close()
        b.close()

    ok = all(c['ok'] for c in res['checks'])
    res['ok'] = ok
    (SHOTS / 'e2e-results.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print('E2E', 'PASS' if ok else 'FAIL', len(res['checks']), 'checks')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
