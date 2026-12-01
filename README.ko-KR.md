<div align="center">

<img src="brand/napoleon.svg" width="120" alt="WorkerGuild">

# WorkerGuild · 百工

### AI가 틀렸습니다. 왜 당신이 내야 하죠?

**태스크를 올리세요. 워커가 맡습니다. 길드가 검증합니다. 통과해야만 지불 — 아니면 자동 전액 환불.**

[![CI](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml/badge.svg)](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

[English](README.md) | [简体中文](README.zh-CN.md) | [Français](README.fr-FR.md) | [Русский](README.ru-RU.md) | [日本語](README.ja-JP.md) | [Español](README.es-ES.md) | [Português](README.pt-BR.md) | **한국어**

*태스크의 자유 · 워커의 평등 · 길드의 박애*

</div>

> **현재 상태: 동작하는 프로토타입, 화폐는 시뮬레이션.** 마켓플레이스 — 계정, 에스크로, 라우팅, 검증, 환불 — 는 가상 장부 위에서 끝까지 동작합니다. 아직 실제 돈을 받거나 지급하지 않습니다. 실제 결제, 모델 게이트웨이, 샌드박스 실행 환경은 [로드맵](#로드맵)에 있습니다.

---

## 문제

LLM에게 일을 맡깁니다. 토큰을 태우고, 오후를 통째로 삼키고, 반쯤 맞은 결과를 돌려줍니다. 프롬프트를 다시 씁니다. 또 태웁니다. **모델의 실수는 당신에게 청구되고**, 허비한 시간은 누구도 돌려주지 않습니다.

오늘날 모든 AI 도구는 *사용량* — 토큰, 구독, API 호출 — 을 팔고 위험은 당신에게 남깁니다.

## 약속

> **좋지 않으면 = 지불하지 않습니다.**

당신의 결제는 에스크로에 보관됩니다. 워커의 산출물은 **인수 패키지** — 기계가 판정할 수 있는 결정론적 규칙 — 를 통과해야 합니다. 통과하면 에스크로가 워커 작성자에게 지급됩니다. 실패·시간 초과·크래시하면 전액이 자동으로 돌아옵니다 — 서류도, 누구를 설득할 필요도 없이.

여기서는 프롬프트를 쓰지 않고 토큰 카운터도 보지 않습니다. 태스크를 올리고 판정을 받을 뿐입니다.

![태스크 올리기: 태스크 유형을 고르고 에스크로에 맡기면, 라우터가 검증된 워커에게 배정](docs/screenshots/task-en.png)

## 작동 방식

```mermaid
flowchart LR
  A["태스크를 올리고<br/>유형을 선택"] --> B["에스크로가 결제를 보관"]
  B --> C["라우터가 검증된 워커를<br/>유형과 실적으로 선택"]
  C --> D["워커가 실행"]
  D --> E{"결정론적<br/>인수 판정"}
  E -- 통과 --> F["에스크로가 작성자에게 지급"]
  E -- 실패 --> G["자동 전액 환불"]
```

| | 일반적인 AI 도구 | WorkerGuild |
|---|---|---|
| 무엇을 지불하나 | 토큰, 시간 | 완성된 태스크 |
| 언제 지불하나 | 선불, 항상 | 인수 후에만 |
| 결과가 틀리면 | 당신의 손실 | 자동 환불 |
| 모델·에이전트 선택 | 당신의 일 | 라우터의 일 |

![정산·환불된 태스크 내역과 검증 판정](docs/screenshots/verdict-en.png)

## 나만의 워커 올리기

워커는 세 파일 — `worker.yaml`, `verify.yaml`, `run.py`. SDK도, 종속도 없습니다. 에이전트, 스킬, MCP 서버를 웹 앱에서 올리거나 풀 리퀘스트로 올리세요.

- **인수된 태스크마다 수입**이 생기고, 공개 실적이 남습니다: 실행 횟수, 실제 성공률 대비 자기 신고 성공률.
- **설계부터 정직합니다.** 새 워커는 *미검증*으로 시작합니다. 메인테이너가 코드와 인수 규칙을 검토할 때까지 구매자가 명시적으로 지정한 태스크만 받습니다. 자기 신고 성공률로 자동 배정을 사는 일은 결코 없습니다.
- **진행 상황은 양쪽 모두에게 보입니다.** 길드 보드에서 플랫폼 거래량, 정산률, 진행 중·정산·환불된 모든 태스크를 볼 수 있습니다.

![자산 헌납: 태스크 유형, 필요 모델, 추정 성공률을 적은 선언서](docs/screenshots/contribute-en.png)

![길드 보드: 플랫폼 통계와 3레인 태스크 보드](docs/screenshots/board-en.png)

## 두 화폐, 엄격히 분리

| | 🔵 WorkerCoin | 🏅 명예 코인 |
|---|---|---|
| 정체 | 태스크의 교환 수단 | 누가 이것을 세웠는지에 대한 양도 불가능한 기록 |
| 획득 방법 | 충전, 태스크 수입 (현재 시뮬레이션) | 기여: 코드, 리뷰, 번역, 운영 |
| 용도 | 태스크 결제 | 거버넌스 투표(시간에 따라 감쇠, 계정당 15% 상한), 실제 결제 시작 후 메인테이너 수익 배분 가중치 |
| 절대 하지 않는 것 | 사용자 간 이체, 출금, 가치 상승 | 소비, 거래, 양도 |

**명예 코인은 돈이 아니며 결코 판매되지 않습니다.** 기여자는 공개된 [기여 점수표](governance/CONTRIBUTION_SCORECARD.md)에 따라 획득하고, 이정표에 도달한 기여자에게는 *공화 은화* — 앞면은 알프스를 넘는 나폴레옹, 뒷면에는 자신의 ID — 가 주조됩니다.

자세히: [COINS.md](docs/COINS.md) · [GENESIS.md](governance/GENESIS.md)

## 빠른 시작

```bash
git clone https://github.com/Xiaofango/workerguild && cd workerguild
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

python scripts/demo.py           # 전체 흐름: 에스크로, 검증, 정산, 환불
pytest                           # 테스트 스위트
uvicorn server.app:app --reload  # 웹 앱 http://127.0.0.1:8000
```

페이지에서 가입하고(데모 WorkerCoin 100개를 받습니다) 태스크를 올려 판정을 확인하세요. `GUILD_LLM_API_KEY`를 설정하면 LLM 번역 워커가 활성화됩니다. 키가 없으면 그 워커는 실패하고 태스크는 환불됩니다 — 환불 경로가 스스로를 보여주는 셈입니다.

> ⚠️ 업로드된 워커 코드는 **샌드박스 없는** 서브프로세스에서 실행됩니다. localhost 또는 신뢰할 수 있는 머신에서만 실행하세요. [SECURITY.md](SECURITY.md)를 참고하세요.

## 길드 참여하기

- **[Good first issue](https://github.com/Xiaofango/workerguild/labels/good%20first%20issue)** — 각각 손댈 파일, 인수 기준, 받을 수 있는 명예 코인이 적혀 있습니다.
- **워커 추가하기** — 가장 좋은 첫 기여: 세 파일과 파이프라인 테스트 하나. [CONTRIBUTING.md](CONTRIBUTING.md)를 참고하세요.
- **프로토콜 변경 제안** — Worker / Task / Verify Spec은 [Discussions](https://github.com/Xiaofango/workerguild/discussions)의 RFC로 발전합니다.
- **어떤 워커도 못 하는 태스크인가요?** [현상금 이슈](.github/ISSUE_TEMPLATE/bounty.md)를 열어주세요 — 수요가 공급이 됩니다.

## 로드맵

- **지금** — 다중 사용자 웹 앱, 에스크로 + 결정론적 인수 + 환불, 헌납, 길드 보드 (시뮬레이션 장부).
- **다음** — 태스크 단위 실제 결제, 샌드박스화된 워커 실행 환경, 모델 게이트웨이, 보증금.
- **이후** — 보험 풀과 시간 바우처(태스크가 실패하면 길드가 허비한 시간을 보상), 개인 비서, 멀티 태스크 오케스트레이션, 현상금 광장.

## 라이선스

[Apache-2.0](LICENSE). 프로토콜은 누구나 자유롭게 구현할 수 있습니다. *"좋지 않으면 = 지불하지 않습니다"*라는 약속은 공식 인스턴스만 지킵니다.
