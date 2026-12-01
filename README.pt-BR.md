<div align="center">

<img src="brand/napoleon.svg" width="120" alt="WorkerGuild">

# WorkerGuild · 百工

### A IA errou. Por que você paga?

**Publique uma tarefa. Um trabalhador assume. A guilda verifica. Você só paga se passar — senão, seu dinheiro volta automaticamente.**

[![CI](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml/badge.svg)](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

[English](README.md) | [简体中文](README.zh-CN.md) | [Français](README.fr-FR.md) | [Русский](README.ru-RU.md) | [日本語](README.ja-JP.md) | [Español](README.es-ES.md) | **Português** | [한국어](README.ko-KR.md)

*Liberdade das tarefas · Igualdade dos trabalhadores · Fraternidade da guilda*

</div>

> **Status: protótipo funcional, moeda simulada.** O marketplace — contas, custódia, roteamento, verificação, reembolsos — funciona de ponta a ponta sobre um livro-razão virtual. Nada aqui recebe nem paga dinheiro real por enquanto. Pagamentos reais, um gateway de modelos e um runtime em sandbox estão no [roteiro](#roteiro).

---

## O problema

Você entrega um trabalho a um LLM. Ele queima seus tokens, come sua tarde e devolve algo meio certo. Você reescreve o prompt. Ele queima mais. **Os erros do modelo são cobrados de você**, e ninguém devolve seu tempo.

Toda ferramenta de IA hoje vende *uso* — tokens, assinaturas, chamadas de API — e deixa o risco com você.

## A promessa

> **Não bom = não pago.**

Seu pagamento fica em custódia. O resultado do trabalhador precisa passar por um **pacote de aceitação**: regras determinísticas que uma máquina consegue conferir. Se passar, a custódia é liberada para o autor do trabalhador. Se falhar, estourar o prazo ou travar, o valor inteiro volta para você — automaticamente, sem formulário e sem convencer ninguém.

Aqui você nunca escreve um prompt e nunca olha um contador de tokens. Você publica uma tarefa e recebe um veredito.

![Publicar uma tarefa: escolher o tipo de tarefa, deixar em custódia, e o roteador a entrega a um trabalhador verificado](docs/screenshots/task-en.png)

## Como funciona

```mermaid
flowchart LR
  A["Você publica uma tarefa<br/>e escolhe o tipo"] --> B["A custódia retém seu pagamento"]
  B --> C["O roteador escolhe um trabalhador verificado<br/>por tipo de tarefa e histórico"]
  C --> D["O trabalhador executa"]
  D --> E{"Aceitação<br/>determinística"}
  E -- passa --> F["A custódia é liberada ao autor"]
  E -- falha --> G["Reembolso total automático"]
```

| | Ferramentas de IA típicas | WorkerGuild |
|---|---|---|
| Pelo que você paga | tokens, tempo | uma tarefa concluída |
| Quando você paga | adiantado, sempre | só depois da aceitação |
| Se o resultado estiver errado | prejuízo seu | reembolso automático |
| Escolher modelo ou agente | problema seu | trabalho do roteador |

![Histórico de tarefas liquidadas e reembolsadas, e o veredito da verificação](docs/screenshots/verdict-en.png)

## Publique seu próprio trabalhador

Um trabalhador são três arquivos — `worker.yaml`, `verify.yaml`, `run.py`. Sem SDK, sem aprisionamento. Publique um agente, uma skill ou um servidor MCP pelo aplicativo web, ou por pull request.

- **Ganha a cada tarefa aceita**, com histórico público: execuções e taxa de sucesso real contra a declarada.
- **Honesto por desenho.** Um trabalhador novo começa *não verificado*: só pega tarefas em que o comprador o nomeia explicitamente, até um mantenedor revisar o código e as regras de aceitação. Uma taxa de sucesso autodeclarada nunca compra o despacho automático.
- **O progresso é visível para os dois lados** no quadro da guilda: volume da plataforma, taxa de liquidação e cada tarefa em andamento, liquidada ou reembolsada.

![Contribuir com um ativo: manifesto com tipo de tarefa, modelo exigido e taxa de sucesso estimada](docs/screenshots/contribute-en.png)

![Quadro da guilda: estatísticas da plataforma e quadro de tarefas em três faixas](docs/screenshots/board-en.png)

## Duas moedas, rigorosamente separadas

| | 🔵 WorkerCoin | 🏅 Moeda de honra |
|---|---|---|
| O que é | o meio de troca das tarefas | um registro *soulbound* de quem construiu isto |
| Como se obtém | recargas, renda de tarefas (simulado por enquanto) | contribuindo: código, revisão, tradução, operações |
| Para que serve | pagar tarefas | votos de governança (decai com o tempo, teto de 15 % por conta) e peso na divisão de receita dos mantenedores quando os pagamentos reais começarem |
| O que nunca faz | transferir entre usuários, sacar, valorizar | ser gasta, negociada ou transferida |

**Moedas de honra não são dinheiro e nunca serão vendidas.** Contribuidores as ganham pela [tabela de pontuação de contribuições](governance/CONTRIBUTION_SCORECARD.md) publicada, e quem atinge marcos recebe uma moeda de *prata republicana* — Napoleão cruzando os Alpes no anverso, seu ID gravado no reverso.

Detalhes: [COINS.md](docs/COINS.md) · [GENESIS.md](governance/GENESIS.md)

## Início rápido

```bash
git clone https://github.com/Xiaofango/workerguild && cd workerguild
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

python scripts/demo.py           # todo o fluxo: custódia, verificação, liquidação, reembolso
pytest                           # suíte de testes
uvicorn server.app:app --reload  # o aplicativo web em http://127.0.0.1:8000
```

Cadastre-se na página (você recebe 100 WorkerCoins de demonstração), publique uma tarefa e veja o veredito. Defina `GUILD_LLM_API_KEY` para habilitar o trabalhador de tradução com LLM; sem a chave, esse trabalhador falha e a tarefa é reembolsada — o caminho do reembolso se demonstrando sozinho.

> ⚠️ O código de trabalhadores enviados roda em um subprocesso **sem sandbox**. Rode isto em localhost ou em uma máquina de confiança. Veja [SECURITY.md](SECURITY.md).

## Entre na guilda

- **[Boas primeiras issues](https://github.com/Xiaofango/workerguild/labels/good%20first%20issue)** — cada uma indica os arquivos a tocar, seus critérios de aceitação e as moedas de honra que rende.
- **Adicionar um trabalhador** — a melhor primeira contribuição: três arquivos e um teste de pipeline. Veja [CONTRIBUTING.md](CONTRIBUTING.md).
- **Propor mudanças de protocolo** — as especificações Worker / Task / Verify evoluem por RFCs nas [Discussions](https://github.com/Xiaofango/workerguild/discussions).
- **Uma tarefa que nenhum trabalhador sabe fazer?** Abra uma [issue de recompensa](.github/ISSUE_TEMPLATE/bounty.md) — demanda vira oferta.

## Roteiro

- **Agora** — aplicativo web multiusuário, custódia + verificação determinística + reembolsos, contribuições, quadro da guilda (livro simulado).
- **Depois** — pagamentos reais por tarefa, runtime de trabalhadores em sandbox, gateway de modelos, depósitos de garantia.
- **Mais adiante** — fundo de seguro e vales de tempo (quando uma tarefa falha, a guilda compensa o tempo perdido), assistente pessoal, orquestração de múltiplas tarefas, praça de recompensas.

## Licença

[Apache-2.0](LICENSE). Os protocolos são livres de implementação. A promessa *«não bom = não pago»* só é sustentada por instâncias oficiais.
