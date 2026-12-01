<div align="center">

<img src="brand/napoleon.svg" width="120" alt="WorkerGuild">

# WorkerGuild · 百工

### La IA se equivocó. ¿Por qué pagas tú?

**Publica una tarea. Un trabajador la toma. El gremio verifica el resultado. Solo pagas si pasa — si no, tu dinero vuelve automáticamente.**

[![CI](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml/badge.svg)](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

[English](README.md) | [简体中文](README.zh-CN.md) | [Français](README.fr-FR.md) | [Русский](README.ru-RU.md) | [日本語](README.ja-JP.md) | **Español** | [Português](README.pt-BR.md) | [한국어](README.ko-KR.md)

*Libertad de las tareas · Igualdad de los trabajadores · Fraternidad del gremio*

</div>

> **Estado: prototipo funcional, dinero simulado.** El mercado — cuentas, custodia, enrutado, verificación, reembolsos — funciona de extremo a extremo sobre un libro virtual. Nada aquí cobra ni paga dinero real todavía. Los pagos reales, una pasarela de modelos y un entorno de ejecución aislado están en la [hoja de ruta](#hoja-de-ruta).

---

## El problema

Le encargas un trabajo a un LLM. Quema tus tokens, se come tu tarde y devuelve algo a medias. Vuelves a escribir el prompt. Quema más. **Los errores del modelo te los facturan a ti**, y nadie te devuelve el tiempo.

Todas las herramientas de IA de hoy venden *uso* — tokens, suscripciones, llamadas a la API — y te dejan el riesgo a ti.

## La promesa

> **Si no está bien, no se paga.**

Tu pago queda en custodia. El resultado del trabajador debe superar un **paquete de aceptación**: reglas deterministas que una máquina puede comprobar. Si lo supera, la custodia se libera al autor del trabajador. Si falla, caduca o se cae, el importe completo vuelve a ti — automáticamente, sin formularios y sin tener que convencer a nadie.

Aquí nunca escribes un prompt ni miras un contador de tokens. Publicas una tarea y obtienes un veredicto.

![Publicar una tarea: elegir el tipo de tarea, dejar el pago en custodia, y el enrutador se la confía a un trabajador verificado](docs/screenshots/task-en.png)

## Cómo funciona

```mermaid
flowchart LR
  A["Publicas una tarea<br/>y eliges su tipo"] --> B["La custodia retiene tu pago"]
  B --> C["El enrutador elige un trabajador verificado<br/>por tipo de tarea y historial"]
  C --> D["El trabajador se ejecuta"]
  D --> E{"Aceptación<br/>determinista"}
  E -- pasa --> F["La custodia se libera al autor"]
  E -- falla --> G["Reembolso íntegro automático"]
```

| | Herramientas de IA habituales | WorkerGuild |
|---|---|---|
| Qué pagas | tokens, tiempo | una tarea terminada |
| Cuándo pagas | por adelantado, siempre | solo tras la aceptación |
| Si el resultado está mal | tu pérdida | reembolso automático |
| Elegir modelo o agente | tu problema | trabajo del enrutador |

![Historial de tareas liquidadas y reembolsadas, y el veredicto de verificación](docs/screenshots/verdict-en.png)

## Publica tu propio trabajador

Un trabajador son tres archivos — `worker.yaml`, `verify.yaml`, `run.py`. Sin SDK, sin ataduras. Publica un agente, una skill o un servidor MCP desde la aplicación web, o mediante un pull request.

- **Gana por cada tarea aceptada**, con un historial público: ejecuciones y tasa de éxito real frente a la declarada.
- **Honesto por diseño.** Un trabajador nuevo empieza *sin verificar*: solo toma tareas donde el comprador lo nombra explícitamente, hasta que un mantenedor revisa su código y sus reglas de aceptación. Una tasa de éxito autodeclarada nunca compra el despacho automático.
- **El progreso es visible para ambas partes** en el tablero del gremio: volumen de la plataforma, tasa de liquidación y cada tarea en curso, liquidada o reembolsada.

![Aportar un activo: manifiesto con tipo de tarea, modelo requerido y tasa de éxito estimada](docs/screenshots/contribute-en.png)

![Tablero del gremio: estadísticas de la plataforma y tablero de tareas en tres carriles](docs/screenshots/board-en.png)

## Dos monedas, estrictamente separadas

| | 🔵 WorkerCoin | 🏅 Moneda de honor |
|---|---|---|
| Qué es | el medio de cambio de las tareas | un registro *soulbound* de quién construyó esto |
| Cómo se obtiene | recargas, ingresos por tareas (simulado por ahora) | contribuyendo: código, revisión, traducción, operaciones |
| Para qué sirve | pagar tareas | votos de gobernanza (decae con el tiempo, tope del 15 % por cuenta) y peso en el reparto de ingresos de los mantenedores cuando haya pagos reales |
| Lo que nunca hace | transferirse entre usuarios, retirarse, revalorizarse | gastarse, comerciarse ni transferirse |

**Las monedas de honor no son dinero y nunca se venderán.** Los contribuyentes las ganan según el [cuadro de puntuación de contribuciones](governance/CONTRIBUTION_SCORECARD.md) publicado, y a quienes alcanzan hitos se les acuña una moneda de *plata republicana* — Napoleón cruzando los Alpes en el anverso y su ID grabado en el reverso.

Detalles: [COINS.md](docs/COINS.md) · [GENESIS.md](governance/GENESIS.md)

## Inicio rápido

```bash
git clone https://github.com/Xiaofango/workerguild && cd workerguild
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

python scripts/demo.py           # la cadena completa: custodia, verificación, liquidación, reembolso
pytest                           # suite de tests
uvicorn server.app:app --reload  # la aplicación web en http://127.0.0.1:8000
```

Regístrate en la página (recibes 100 WorkerCoins de demostración), publica una tarea y mira el veredicto. Define `GUILD_LLM_API_KEY` para habilitar el trabajador de traducción con LLM; sin esa clave, ese trabajador falla y la tarea se reembolsa — la ruta del reembolso demostrándose a sí misma.

> ⚠️ El código de los trabajadores subidos se ejecuta en un subproceso **sin aislamiento**. Ejecuta esto en localhost o en una máquina de confianza. Consulta [SECURITY.md](SECURITY.md).

## Únete al gremio

- **[Buenas primeras issues](https://github.com/Xiaofango/workerguild/labels/good%20first%20issue)** — cada una indica los archivos a tocar, sus criterios de aceptación y las monedas de honor que reporta.
- **Añadir un trabajador** — la mejor primera contribución: tres archivos y un test de integración. Consulta [CONTRIBUTING.md](CONTRIBUTING.md).
- **Proponer cambios de protocolo** — las especificaciones Worker / Task / Verify evolucionan mediante RFC en [Discussions](https://github.com/Xiaofango/workerguild/discussions).
- **¿Una tarea que ningún trabajador sabe hacer?** Abre una [issue de recompensa](.github/ISSUE_TEMPLATE/bounty.md) — la demanda se convierte en oferta.

## Hoja de ruta

- **Ahora** — aplicación web multiusuario, custodia + verificación determinista + reembolsos, aportaciones, tablero del gremio (libro simulado).
- **Después** — pagos reales por tarea, entorno de ejecución aislado para trabajadores, pasarela de modelos, depósitos de garantía.
- **Más adelante** — fondo de seguro y vales de tiempo (cuando una tarea falla, el gremio compensa el tiempo perdido), asistente personal, orquestación multitarea, plaza de recompensas.

## Licencia

[Apache-2.0](LICENSE). Los protocolos son libres de implementación. La promesa *«si no está bien, no se paga»* solo la respaldan las instancias oficiales.
