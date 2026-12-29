# EVIDENCE — 의견서 도우미 (uigyeonseo-doumi)

> 이 저장소의 숫자·규칙·화면이 어디서 왔고 어떻게 확인했는지 남긴다. 2026-12-29.

## 1. 데이터·규칙 출처

| 항목 | 내용 | 확인 |
| --- | --- | --- |
| 5문단 틀 | `data/rules.js` `paragraphTitles` — 사안 개요·사실 경위·관련 규정·조치 내용·재발 방지 및 지도 계획 | `tests/test_engine.py::test_data_shape` |
| 유형 6종 | 교내 흡연·무단결석·휴대전화·교내 분쟁·시설물 훼손·기타 — 유형마다 학교생활규정 예시 조항·규칙 문구 | `test_data_shape` |
| 금지 표현 사전 | 27개 표현 → 중립 대체 표현 (`forbidden`) | `test_sanitize_examples` · `test_check_forbidden_counts` |
| 가상 사례 3종 | 교내 흡연 · 무단결석 3일 · 친구에게 욕설 — 실명·학번·연락처 없음(‘학생 A’) | `test_no_personal_info_in_cases` · `test_three_cases_compose_cleanly` |
| 공식 출처 | 국가법령정보센터 `law.go.kr`, 초·중등교육법 시행령(제31조 학생 징계) `law.go.kr`, 교육부 `moe.go.kr` — 모두 `https://` | `test_data_shape` |
| 내부 시나리오 | 24건(유형 6 × 변형 4) — 깨끗한 원문 6 + 금지 표현 30개를 섞은 18건 | `data/scenarios.js` |

- 문단 틀·화법·금지 표현 사전은 일반적인 예시이며 **법적·징계 판단을 대신하지 않는다**. 최종 검토·서명은 교사가 하고 규정 적용은 학교생활규정·학생선도위원회가 정한다.

## 2. 실측 재현

| 명령 | 결과(2026-12-29) |
| --- | --- |
| `python3 -m unittest discover -s tests` | 11 tests OK |
| `python3 scripts/benchmark.py` | 시나리오 24건 · 유형 6 · 금지 표현 27 · 앱 문단 120/120(누락 0/120) · 잔존 0 · 탐지 30/30(1.000) · 오탐 0 · 정확 24/24 · 250초 · Baseline 문단 72/120(누락 48/120) · 잔존 60 · 정확 0/24 · 2400초 |
| `python3 scripts/benchmark.py --gate --no-write` | GATE PASS |
| `python3 scripts/verify_doc_sync.py --gate` | DOC SYNC PASS — 14개 숫자 × 3개 문서 |
| `LD_LIBRARY_PATH=/workspace/pwlibs python3 scripts/make_screenshots.py` | E2E PASS 11 checks (Chromium) |
| `ui-craft-harness verify_ui_craft.py --file index.html --strict` | CORE 6/6 · EXT 9/9 · craft_score 100.0 A+ · GATE 3/3 PASS |
| `ui-craft-harness slop_scan.py check --path . --gate` | fail 0 · warn 0 · info 0 |
| `agentic-repo-standard repo_standard.py lint` | PASS 100.0 (RS-1~RS-10) |

## 3. 화면 증빙 (`docs/screenshots/`)

| 파일 | 내용 |
| --- | --- |
| `og.png` | 1200×630 공유 카드 (사이트 루트 `og.png` 와 같은 파일) |
| `01-desktop-top.png` · `02-desktop-full.png` | 데스크톱 첫 화면·전체 |
| `03-demo-case3.png` | 사례 3(친구에게 욕설) → ‘양아치·문제아’ 탐지·치환 |
| `04-demo-typed.png` | 직접 입력(상습·말썽) → 탐지 + 중립 치환 |
| `05-mobile-390-top.png` · `06-mobile-390-full.png` | 390×844 모바일(가로 넘침 0px) |
| `07-mobile-390-demo.png` | 모바일 데모 |
| `08-print-a4.png` | A4 인쇄 미리보기 |
| `e2e-results.json` | Chromium 자동 점검 11항목 결과 |

## 4. 시험·점검 스크립트

- `tests/test_engine.py` — 데이터 모양·개인정보 없음·24건 5문단·잔존 0·탐지·치환 예시·검사 횟수·Baseline 열세·빠진 입력·사례 3종·엔진이 외부 요청을 쓰지 않음·면책 문구.
- `scripts/benchmark.py --gate` — 문단 누락 0, 잔존 0, 탐지 1.000, 오탐 0, 정확 24/24, Baseline 보다 나음.
- CI(`.github/workflows/ci.yml`) — gitleaks, 파이썬 구문 검사, 단위 시험, 벤치마크 게이트, 문서 대조, 로컬 서버 200 확인.

## 5. 배포·CI 확인 (2026-12-29)

- 저장소: https://github.com/changgi/uigyeonseo-doumi (public, MIT) · 라이브: https://changgi.github.io/uigyeonseo-doumi/ (GitHub Pages main/root, HTTP 200)
- 라이브 E2E: `python3 scripts/make_screenshots.py --live https://changgi.github.io/uigyeonseo-doumi/` → PASS (`docs/screenshots/e2e-results.json` 의 base가 라이브 URL)
- 라이브 ui-craft: `verify_ui_craft.py --url https://changgi.github.io/uigyeonseo-doumi/ --strict` → craft_score 100.0 A+ · GATE 3/3 PASS
- CI: GitHub Actions 「CI」 success (gitleaks · 구문 검사 · 단위 시험 · 벤치마크 게이트 · 문서 대조 · 로컬 서버 200). `.github/workflows/ci.yml` 은 gh 앱에 workflows 권한이 없어 push 가 거부되어 GitHub 웹 UI로 커밋했다.
