#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""benchmark.py — 의견서 도우미: 단순 Baseline vs 앱 로직 실측 (내부 시나리오 24건).

  python3 scripts/benchmark.py                    # reports/benchmark.json 기록
  python3 scripts/benchmark.py --gate --no-write  # 게이트
"""
import argparse
import json
import pathlib
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import engine_run as er  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'reports' / 'benchmark.json'
REPEATS = 7


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--gate', action='store_true')
    ap.add_argument('--no-write', action='store_true')
    args = ap.parse_args()
    ctx = er.load()
    scs = er.scenarios(ctx)
    data = er.data(ctx)
    titles = data['paragraphTitles']

    rows = []
    for sc in scs:
        app = er.compose(ctx, sc['input'])
        base = er.baseline(ctx, sc['input'])
        app_titles = [p['title'] for p in app['paragraphs']]
        app_missing = len(titles) - len(set(app_titles) & set(titles))
        base_missing = len([t for t in titles if t not in [p['title'] for p in base['paragraphs']]])
        app_res = sum(h['count'] for h in app['residual'])
        base_res = sum(h['count'] for h in base['residual'])
        raw_words = [h['w'] for h in app['rawHits']]
        planted = sc['planted']
        detected = all(any(p.startswith(w) or w.startswith(p) for w in raw_words) for p in planted)
        false_pos = len(app['rawHits']) if not planted else max(0, len([w for w in raw_words if not any(p.startswith(w) or w.startswith(p) for p in planted)]))
        rows.append({
            'id': sc['id'], 'type': sc['type'], 'planted': len(planted),
            'appParagraphs': len(app['paragraphs']), 'appMissing': app_missing, 'appResidual': app_res,
            'appChanged': len(app['changed']), 'detected': detected, 'falsePositives': false_pos,
            'baseParagraphs': len(base['paragraphs']), 'baseMissing': base_missing, 'baseResidual': base_res,
            'appExact': app_missing == 0 and app_res == 0 and len(app['paragraphs']) == 5 and app['missing'] == [],
        })

    planted_total = sum(r['planted'] for r in rows)
    planted_scen = sum(1 for r in rows if r['planted'] > 0)
    clean_scen = sum(1 for r in rows if r['planted'] == 0)
    out = {
        'meta': {'generatedAt': '2026-12-29', 'scenarios': len(scs), 'types': len(data['types']),
                 'paragraphs': len(titles), 'forbiddenTerms': len(data['forbidden']), 'repeats': REPEATS,
                 'plantedScenarios': planted_scen, 'cleanScenarios': clean_scen, 'plantedWords': planted_total,
                 'note': '내부 시나리오 실측 · 실사용자 수 아님'},
        'app': {
            'paragraphsProduced': sum(r['appParagraphs'] for r in rows), 'paragraphsExpected': len(titles) * len(scs),
            'missingParagraphs': sum(r['appMissing'] for r in rows),
            'residualForbidden': sum(r['appResidual'] for r in rows),
            'detectedPlanted': sum(r['planted'] for r in rows if r['detected']), 'plantedTotal': planted_total,
            'detectionRecall': round(sum(r['planted'] for r in rows if r['detected']) / planted_total, 3),
            'falsePositives': sum(r['falsePositives'] for r in rows),
            'exactScenarios': sum(1 for r in rows if r['appExact']),
            'seconds': float(er.estimate_seconds(ctx, 'app')),
        },
        'baseline': {
            'paragraphsProduced': sum(r['baseParagraphs'] for r in rows), 'paragraphsExpected': len(titles) * len(scs),
            'missingParagraphs': sum(r['baseMissing'] for r in rows),
            'residualForbidden': sum(r['baseResidual'] for r in rows),
            'scenariosWithForbidden': sum(1 for r in rows if r['baseResidual'] > 0),
            'exactScenarios': sum(1 for r in rows if r['baseMissing'] == 0 and r['baseResidual'] == 0),
            'seconds': float(er.estimate_seconds(ctx, 'baseline')),
        },
        'timeModel': {'baselineSeconds': 2400, 'inputSec': 120, 'reviewEachSec': 20, 'reviewCount': 5, 'exportSec': 30,
                      'note': '사례 입력·확인 120초 + 5문단 검토 5×20초 + 출력 30초. 가정에 기반한 내부 모델값'},
        'scenarios': [{k: r[k] for k in ('id', 'type', 'planted', 'appParagraphs', 'appMissing', 'appResidual', 'appChanged',
                                          'detected', 'falsePositives', 'baseParagraphs', 'baseMissing', 'baseResidual', 'appExact')} for r in rows],
    }
    a, b = out['app'], out['baseline']
    print('시나리오 %d건 · 유형 %d · 금지 표현 %d개 · 문단 5개' % (len(scs), len(data['types']), len(data['forbidden'])))
    print('app      문단 %d/%d (누락 %d) · 금지 표현 잔존 %d · 탐지 %d/%d (%.3f) · 오탐 %d · 정확 %d/%d · %.0fs' % (
        a['paragraphsProduced'], a['paragraphsExpected'], a['missingParagraphs'], a['residualForbidden'],
        a['detectedPlanted'], a['plantedTotal'], a['detectionRecall'], a['falsePositives'], a['exactScenarios'], len(scs), a['seconds']))
    print('baseline 문단 %d/%d (누락 %d) · 금지 표현 잔존 %d (%d개 시나리오) · 정확 %d/%d · %.0fs' % (
        b['paragraphsProduced'], b['paragraphsExpected'], b['missingParagraphs'], b['residualForbidden'],
        b['scenariosWithForbidden'], b['exactScenarios'], len(scs), b['seconds']))
    print('시간 모델: %.1f분 → %.1f분' % (b['seconds'] / 60, a['seconds'] / 60))
    if not args.no_write:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
        print('wrote', OUT)
    if args.gate:
        ok = (a['missingParagraphs'] == 0 and a['residualForbidden'] == 0 and a['exactScenarios'] == len(scs)
              and a['detectionRecall'] == 1.0 and a['falsePositives'] == 0
              and b['missingParagraphs'] > 0 and b['residualForbidden'] > 0)
        print('GATE', 'PASS' if ok else 'FAIL')
        sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
