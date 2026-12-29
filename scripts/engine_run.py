#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""engine_run.py — 브라우저의 engine/uigyeonseo.js 를 QuickJS 에서 그대로 실행하는 시험용 다리."""
import json
import pathlib

import quickjs

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load():
    ctx = quickjs.Context()
    for rel in ('data/rules.js', 'data/scenarios.js', 'engine/uigyeonseo.js'):
        ctx.eval((ROOT / rel).read_text(encoding='utf-8'))  # nextsast:ignore KR-GOV-KISA-1-02-CODE-001 — QuickJS 샌드박스에서 저장소 자체 엔진 JS만 실행(사용자 입력·동적 코드 0)
    return ctx


def _json(ctx, expr):
    return json.loads(ctx.eval('JSON.stringify(' + expr + ')'))  # nextsast:ignore KR-GOV-KISA-1-02-CODE-001 — QuickJS 샌드박스 내부 시험 질의(저장소 상수 expr만)


def data(ctx):
    return _json(ctx, 'UIGYEONSEO_DATA')


def scenarios(ctx):
    return _json(ctx, 'UIGYEONSEO_SCENARIOS')


def compose(ctx, inp):
    return _json(ctx, 'UIGYEONSEO_ENGINE.compose(UIGYEONSEO_DATA, %s)' % json.dumps(inp, ensure_ascii=False))


def baseline(ctx, inp):
    return _json(ctx, 'UIGYEONSEO_ENGINE.baselineCompose(UIGYEONSEO_DATA, %s)' % json.dumps(inp, ensure_ascii=False))


def check(ctx, text):
    return _json(ctx, 'UIGYEONSEO_ENGINE.checkForbidden(UIGYEONSEO_DATA, %s)' % json.dumps(text, ensure_ascii=False))


def sanitize(ctx, text):
    return _json(ctx, 'UIGYEONSEO_ENGINE.sanitize(UIGYEONSEO_DATA, %s)' % json.dumps(text, ensure_ascii=False))


def estimate_seconds(ctx, system):
    return ctx.eval('UIGYEONSEO_ENGINE.estimateSeconds(%s)' % json.dumps(system))  # nextsast:ignore KR-GOV-KISA-1-02-CODE-001 — QuickJS 샌드박스의 자체 함수 호출(시험 입력, 외부 코드 0)
