# uigyeonseo-doumi — 디자인 규칙 (DESIGN.md)

> 화면의 색 · 글꼴 · 간격 · 컴포넌트를 이 문서의 토큰만으로 정한다.
> 최종 갱신: 2026-12-29

## 색 (Color)

- 배경 `--bg #f2f6fc`, 표면 `--surface #ffffff`, 본문 `--ink #14213a`, 보조 `--muted #46587a`, 선 `--line #ccd9ec`.
- 강조 `--accent #1d4ed8`(남색) · 보조 면 `--accent-soft #dbe6ff`.
- 상태: 검사 경고 `--warn-bg #fdecc8` / `--warn-ink #6a3d00`, 깨끗함 `--ok-bg #d8efdf` / `--ok-ink #14532d`.
- 그라데이션·번지는 그림자·유리 표면을 쓰지 않는다.

## 글꼴 (Font)

- 시스템 글꼴: Pretendard → Apple SD Gothic Neo → Noto Sans KR → Malgun Gothic → system-ui. 외부 글꼴 요청 0.
- 크기: h1 `clamp(1.9rem, 6.2vw, 3.1rem)`, h2 `clamp(1.3rem, 3.6vw, 1.65rem)`, 본문 17px(모바일 16.5px), 인쇄 11pt.
- 굵기 400 · 600 · 700 만 쓴다.

## 간격 (Spacing)

- 4px 눈금: 4 · 6 · 8 · 10 · 12 · 14 · 16 · 18 · 20 · 28 · 40. 카드 안쪽 14~16px, 문단 카드 사이 10px.
- 최대 폭 1040px, 좌우 여백 20px(480px 이하 16px).

## 컴포넌트 (Component)

- 단추·입력·선택: 최소 높이 48px, 10px 모서리, 2px 테두리, 초점에서 강조 테두리. 사례 단추는 선택 시 강조 바탕 + 흰 글자(`aria-pressed`).
- 검사 패널: 금지 표현이 있으면 경고 면 + `‘말썽’ ×1 → 지도가 필요한 행동` 목록, 없으면 깨끗함 면.
- 문단 카드: 왼쪽 6px 강조 띠 + 번호 · 제목 · 글자 수 · 본문. 빈 입력 문단은 노란 ‘빈칸’ 카드.
- 전환은 배경·테두리·색만 0.15s. 레이아웃 속성은 움직이지 않는다.

## 접근성 (Accessibility)

- 본문 대비 4.5:1 이상(본문 #14213a on #ffffff ≈ 15:1, 보조 #46587a ≈ 6.8:1).
- `:focus-visible` 3px 외곽선, 건너뛰기 링크, 단일 `<h1>`, `lang="ko"`, 검사 패널 `aria-live`.
- 터치 타깃 44×44px 이상, `touch-action: manipulation`, 확대 차단 금지.
- `prefers-reduced-motion: reduce` 에서 전환·스크롤을 끈다.
- 인쇄(A4)에서 입력 칸·조작부를 숨기고 5문단만 쪽 나눔을 지켜 출력한다.
