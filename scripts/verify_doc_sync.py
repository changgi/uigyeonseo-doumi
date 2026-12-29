#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_doc_sync.py — reports/benchmark.json 의 숫자가 README·BENCHMARK_REPORT·index.html 과 같은지 대조한다."""
import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--gate', action='store_true')
    args = ap.parse_args()
    rep = json.loads((ROOT / 'reports' / 'benchmark.json').read_text(encoding='utf-8'))
    a, b, m = rep['app'], rep['baseline'], rep['meta']
    expect = [
        '%d/%d' % (a['paragraphsProduced'], a['paragraphsExpected']), '%d/%d' % (a['missingParagraphs'], a['paragraphsExpected']),
        '%d/%d' % (b['paragraphsProduced'], b['paragraphsExpected']), '%d/%d' % (b['missingParagraphs'], b['paragraphsExpected']),
        str(a['residualForbidden']), str(b['residualForbidden']),
        '%d/%d' % (a['detectedPlanted'], a['plantedTotal']), '%.3f' % a['detectionRecall'],
        '%d/%d' % (a['exactScenarios'], m['scenarios']), '%d/%d' % (b['exactScenarios'], m['scenarios']),
        '%.1f분' % (b['seconds'] / 60.0), '%.1f분' % (a['seconds'] / 60.0),
        '%d개' % m['forbiddenTerms'], '사례 3종',
    ]
    docs = {p: (ROOT / p).read_text(encoding='utf-8') for p in ('README.md', 'BENCHMARK_REPORT.md', 'index.html')}
    missing = []
    for path, text in docs.items():
        for e in expect:
            if e not in text:
                missing.append('%s 에 "%s" 없음' % (path, e))
    if missing:
        print('DOC SYNC FAIL')
        for x in missing:
            print(' -', x)
        sys.exit(1 if args.gate else 0)
    print('DOC SYNC PASS — %d개 숫자 × %d개 문서 대조' % (len(expect), len(docs)))
    sys.exit(0)


if __name__ == '__main__':
    main()
