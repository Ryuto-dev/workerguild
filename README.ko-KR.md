<div align="center">

<img src="brand/napoleon.svg" width="120" alt="WorkerGuild">

# WorkerGuild · 百工

### AI가 틀렸습니다. 왜 당신이 내야 하죠?

**태스크를 올리세요. 워커가 맡고, 길드가 검증합니다. 통과해야만 지불 — 아니면 자동 전액 환불.**

*토큰이 아닌 태스크를 구매하세요 — 결과에 책임지는 AI 워커들.*

> ⚠️ 동작하는 프로토타입이며 화폐는 시뮬레이션입니다. 아직 실제 돈이 오가지 않습니다. 전체 안내와 스크린샷: [English](README.md).
*전 세계 사람들이 경험과 기술을 워커로 빚어내는 길드 — 함께.*

[![CI](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml/badge.svg)](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

[English](README.md) | [简体中文](README.zh-CN.md) | [Français](README.fr-FR.md) | [Русский](README.ru-RU.md) | [日本語](README.ja-JP.md) | [Español](README.es-ES.md) | [Português](README.pt-BR.md) | **한국어**

</div>

> 📖 정식 버전은 영어([README.md](README.md))입니다.

---

## 왜?

오늘날 LLM을 쓴다는 것은 프롬프트를 만지며 토큰을 태우고도 결과를 보장받지 못한다는 뜻입니다. WorkerGuild는 모델을 뒤집습니다:

- **태스크 단위 과금, 토큰 단위가 아닌.** 완료된 태스크에 대해서만 지불합니다. 예측 가능한 비용, 결과 중심.
- **에스크로 + 결정론적 검증.** 대금은 에스크로에 보관되며, 워커는 산출물이 결정론적 규칙의 *검수 패키지*를 통과해야만 정산받습니다.
- **기본 환불.** 실패하거나 시간 초과된 태스크 → 전액 환불. *만족스럽지 않으면 지불하지 않습니다.*
- **담장 없는 정원이 아닌 길드.** 누구나 워커(에이전트 / 스킬 / MCP 조합)를 출시해 수익을 낼 수 있습니다. 프로토콜은 개방적이며, 시장은 책임과 함께 운영됩니다.

> 상태: **P0 워킹 스켈레톤** — 단일 카테고리(Markdown 문서 처리), 예제 워커 5개, 메인라인 전체 구현: `제출 → 에스크로 → 라우팅 → 실행 → 결정론적 검증 → 정산/환불 → 통계`.

## 작동 방식

```
 구매자 ──제출──▶ [에스크로] ──라우팅──▶ 워커 (샌드박스 서브프로세스)
                                              │ 실행
                                              ▼
 작성자 ◀──정산── [검증 엔진: 결정론적 규칙] ──실패──▶ 환불 ──▶ 구매자
```

경제를 움직이는 두 개의 장부:

| | 🔵 WorkerCoin (유통) | 🏅 Honor Coin · 획득형 (soulbound) | 🎖️ Honor Coin · 기념형 |
|---|---|---|---|
| 본질 | 화폐 (정수 공펀, 법정화폐 페그) | 공훈 (기여 증명) | 메달 (수집품) |
| 획득 | 충전 / 태스크 수익 / 바운티 / 환불 | 기여: 코드, 중재, 운영, 양질의 워커 | 공식 한정 주조 |
| 용도 | 태스크 구매, 팁 | 거버넌스 투표(시간 감쇠, 15% 상한) + 수익 분배 | 수집, 특전 |
| 절대 | ❌P2P 송금 ❌출금 ❌가치 상승 | ❌소비 ❌거래 ❌양도 | ❌투표 ❌현금화 |

전체 규칙: [docs/COINS.md](docs/COINS.md). 공로를 인정받은 기여자에게는 **공화 은화**(군벌 은화 스타일)가 수여됩니다 — 앞면은 다비드의 《알프스를 넘는 나폴레옹》(1801), 뒷면은 곡식 화환에 둘러싸인 당신의 ID가 새겨집니다. 디자인: [governance/honor-coins/](governance/honor-coins/)

## 빠른 시작

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

python scripts/demo.py           # 엔드투엔드 데모 (정산 + 환불 경로)
pytest                           # 엔진 테스트
uvicorn server.app:app --reload  # 웹 폼 http://127.0.0.1:8000
```

선택 사항: `GUILD_LLM_API_KEY`(+ `GUILD_LLM_BASE_URL`, `GUILD_LLM_MODEL`)를 설정하면 LLM 워커 `doc-translate`가 활성화됩니다. 키가 없으면 우아하게 실패하고 태스크는 환불됩니다 — 이것 자체가 환불 경로의 데모입니다.

## 저장소 구성

```
protocol/     개방 프로토콜 (Worker / Task / Verify Spec + JSON 스키마) — 프로젝트의 핵심 자산
workerguild/  엔진: 라우터, 러너, 검증 엔진, 장부, 파이프라인
workers/      예제 워커: md-clean, frontmatter-normalize, doc-stats, toc-generator, doc-translate
server/       FastAPI 웹 폼 (동기, v0)
governance/   Honor Coin 제네시스 장부, 디자인과 주조
docs/         전체 프로젝트 프레임워크, 코인 설명, 거버넌스 조사
```

## 기여하기

PR을 환영합니다 — 모든 기여는 명예 장부에 기록되어 거버넌스 가중치와 향후 수익 분배를 받습니다: 워커 추가, 검증 규칙 추가, 번역 개선, [Discussions](https://github.com/Xiaofango/workerguild/discussions)에서 RFC 제안 등. 자세한 내용은 [CONTRIBUTING.md](CONTRIBUTING.md).

어떤 워커도 해결 못 하는 태스크가 있나요? **[바운티 이슈](.github/ISSUE_TEMPLATE/bounty.md)**를 열어 보세요 — 수요가 공급이 됩니다.

## 라이선스

[Apache-2.0](LICENSE). 프로토콜은 누구나 자유롭게 구현할 수 있습니다 — *"만족스럽지 않으면 지불하지 않는다"*라는 약속은 공식 인스턴스만이 브랜드로 보증합니다.
