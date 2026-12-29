#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""시험 — engine/uigyeonseo.js 를 QuickJS 에서 그대로 실행해 규칙을 확인한다."""
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import engine_run as er  # noqa: E402


class UigyeonseoEngineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ctx = er.load()
        cls.data = er.data(cls.ctx)
        cls.scenarios = er.scenarios(cls.ctx)

    def test_data_shape(self):
        self.assertEqual(len(self.data['types']), 6)
        self.assertEqual(len(self.data['paragraphTitles']), 5)
        self.assertEqual(len(self.data['cases']), 3)
        self.assertEqual(len(self.data['forbidden']), 27)
        for l in self.data['links']:
            self.assertTrue(l['url'].startswith('https://'), l['label'])

    def test_no_personal_info_in_cases(self):
        blob = str(self.data['cases'])
        for bad in ('학번', '@', '010-', '-0000'):
            self.assertNotIn(bad, blob)
        self.assertIn('학생 A', blob)

    def test_all_24_scenarios_five_paragraphs_zero_forbidden(self):
        titles = self.data['paragraphTitles']
        for sc in self.scenarios:
            app = er.compose(self.ctx, sc['input'])
            self.assertEqual([p['title'] for p in app['paragraphs']], titles, sc['id'])
            self.assertEqual(app['residual'], [], sc['id'])
            self.assertEqual(app['missing'], [], sc['id'])
            for p in app['paragraphs']:
                self.assertGreater(len(p['text']), 10, (sc['id'], p['title']))
            self.assertEqual(app['stats']['total'], sum(app['stats']['chars']), sc['id'])

    def test_detection_of_planted_terms(self):
        for sc in self.scenarios:
            app = er.compose(self.ctx, sc['input'])
            words = [h['w'] for h in app['rawHits']]
            for p in sc['planted']:
                self.assertTrue(any(w.startswith(p) or p.startswith(w) for w in words), (sc['id'], p, words))
            if not sc['planted']:
                self.assertEqual(words, [], sc['id'])

    def test_sanitize_examples(self):
        r = er.sanitize(self.ctx, '상습 결석과 말썽, 문제아라는 말')
        self.assertEqual(r['residual'], [])
        self.assertIn('여러 차례', r['text'])
        self.assertIn('지도가 필요한 행동', r['text'])
        self.assertIn('지도가 필요한 학생', r['text'])
        self.assertNotIn('상습', r['text'])

    def test_check_forbidden_counts(self):
        hits = er.check(self.ctx, '문제아 문제아 상습')
        d = {h['w']: h['count'] for h in hits}
        self.assertEqual(d['문제아'], 2)
        self.assertEqual(d['상습'], 1)

    def test_baseline_misses_two_paragraphs_and_keeps_terms(self):
        for sc in self.scenarios:
            base = er.baseline(self.ctx, sc['input'])
            self.assertEqual(len(base['paragraphs']), 3)
            self.assertEqual(len(self.data['paragraphTitles']) - len(base['paragraphs']), 2)
            if sc['planted']:
                self.assertGreater(sum(h['count'] for h in base['residual']), 0, sc['id'])

    def test_missing_fields(self):
        inp = dict(self.scenarios[0]['input'])
        inp['facts'] = '  '
        app = er.compose(self.ctx, inp)
        self.assertEqual(app['missing'], ['facts'])
        inp['action'] = ''
        self.assertEqual(er.compose(self.ctx, inp)['missing'], ['facts', 'action'])

    def test_three_cases_compose_cleanly(self):
        for c in self.data['cases']:
            app = er.compose(self.ctx, c['input'])
            self.assertEqual(app['residual'], [], c['name'])
            self.assertEqual(len(app['paragraphs']), 5)
            self.assertGreater(len(app['changed']), 0, c['name'])

    def test_engine_is_self_contained(self):
        code = (ROOT / 'engine' / 'uigyeonseo.js').read_text(encoding='utf-8')
        for bad in ('fetch(', 'XMLHttpRequest', 'localStorage', 'document.', 'eval('):  # nextsast:ignore KR-GOV-KISA-1-02-CODE-001 — 자체 엔진 JS에 금지 API가 없는지 보는 문자열 목록
            self.assertNotIn(bad, code)

    def test_disclaimer(self):
        self.assertIn('법적·징계 판단', self.data['meta']['disclaimer'])
        self.assertIn('최종 검토', self.data['meta']['disclaimer'])


if __name__ == '__main__':
    unittest.main()
