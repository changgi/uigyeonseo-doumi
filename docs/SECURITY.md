# uigyeonseo-doumi — 위협 모델 (SECURITY.md)

> 위험을 재는 기준. 기능을 더할 때 **신뢰 경계**를 먼저 본다.
> 최종 갱신: 2026-12-29

## 자산 (Assets)

- 교사가 입력하는 사안 내용 — 학생 개인정보가 섞일 수 있어 브라우저 밖으로 내보내지 않는다(저장·전송 0).
- 문단 틀·금지 표현 사전·유형별 규정 예시(`data/rules.js`)의 무결성.
- 저장소의 정적 자산과 GitHub Pages 배포.

## 행위자 (Actors)

- 방문자(교사), 기여자·에이전트, 공식 출처 사이트(법령정보센터·교육부), 링크를 악용하려는 제3자.

## 신뢰 경계 (Trust boundaries)

- 입력 폼(유형·날짜·텍스트 상자)과 초안 출력 — 모두 브라우저 안, 서버 없음.
- 공식 출처 링크(`https://www.law.go.kr` 등) — 누르면 다른 출처로 나간다.
- GitHub Actions 의 외부 행동(체크아웃·gitleaks).

## 위협 (Threats · STRIDE)

- **정보 노출(Information disclosure)**: 교사가 학생 실명·학번을 입력하고 그것이 어디론가 전송된다 → 네트워크 요청 0(엔진에 `fetch`·`XMLHttpRequest`·`localStorage` 없음, 시험이 막는다). ‘학생 개인정보를 입력하지 마세요’ 안내를 페이지·README·인쇄물에 둔다.
- **변조(Tampering)**: 금지 표현 사전이나 대체 표현이 바뀌어 낙인 표현이 남는다 → 시험 11개가 잔존 0·탐지 30/30·사례 3종 치환·모든 링크 `https://` 를 고정한다.
- **스크립트 주입(Spoofing/Tampering)**: 입력에 HTML 이 섞여 주입된다 → 화면은 `textContent` 로만 그린다(innerHTML 0). 외부 링크는 `rel="noopener noreferrer"`.
- **오용(Misuse)**: 초안을 법적·징계 판단으로 오해한다 → 면책 문구(“법적·징계 판단을 대신하지 않는다, 최종 검토·서명은 교사가 한다”)를 항상 표시한다.

## 비밀 관리 (Secrets)

- 저장소에 키·토큰·비밀을 두지 않는다(외부 API 0). CI 는 기본 `GITHUB_TOKEN` 을 읽기 전용으로만 쓴다.
- 개인정보·실명 0 — 사례와 시나리오는 모두 가상, ‘학생 A’만 사용.

## 취약점 신고 (Reporting)

- GitHub 저장소의 비공개 보안 이슈(Report a vulnerability) 또는 이슈로 알린다. 7일 안에 확인해 재현 → 수정 → 공개 순으로 처리한다.
