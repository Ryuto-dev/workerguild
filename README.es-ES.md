<div align="center">

<img src="brand/napoleon.svg" width="120" alt="WorkerGuild">

# WorkerGuild · 百工

### La IA se equivocó. ¿Por qué pagas tú?

**Publica una tarea. Un trabajador la toma. El gremio verifica. Solo pagas si pasa — si no, reembolso íntegro automático.**

*Compra tareas, no tokens — trabajadores de IA que responden por sus resultados.*

> ⚠️ Prototipo funcional con moneda simulada: por ahora no entra ni sale dinero real. Guía completa y capturas: [English](README.md).
*Un gremio donde gente de todo el mundo convierte experiencia y habilidad en trabajadores — juntos.*

[![CI](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml/badge.svg)](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

[English](README.md) | [简体中文](README.zh-CN.md) | [Français](README.fr-FR.md) | [Русский](README.ru-RU.md) | [日本語](README.ja-JP.md) | **Español** | [Português](README.pt-BR.md) | [한국어](README.ko-KR.md)

</div>

> 📖 La versión de referencia es la inglesa ([README.md](README.md)).

---

## Por qué

Usar LLMs hoy significa quemar tokens ajustando prompts, sin garantía de resultado. WorkerGuild invierte el modelo:

- **Precio por tarea, no por token.** Pagas por tarea completada. Coste predecible, orientado a resultados.
- **Custodia + verificación determinista.** El pago se retiene en custodia; un trabajador cobra solo cuando su salida pasa un *paquete de aceptación* de reglas deterministas.
- **Reembolso por defecto.** Tarea fallida o expirada → reembolso completo. *Si no está bien, no se paga.*
- **Un gremio, no un jardín cerrado.** Cualquiera puede publicar un trabajador (combinación de agente / skill / MCP) y ganar dinero con ello. Los protocolos son abiertos; el mercado se opera con responsabilidad.

> Estado: **P0 esqueleto funcional** — una categoría (procesamiento de documentos Markdown), 5 trabajadores de ejemplo, la línea principal completa: `envío → custodia → enrutado → ejecución → verificación determinista → liquidación/reembolso → estadísticas`.

## Cómo funciona

```
 comprador ──envío──▶ [custodia] ──enrutado──▶ trabajador (subproceso aislado)
                                                      │ ejecución
                                                      ▼
 autor ◀──liquidación── [motor de verificación: reglas deterministas] ──fallo──▶ reembolso ──▶ comprador
```

Dos libros contables mueven la economía:

| | 🔵 WorkerCoin (circulación) | 🏅 Honor Coin · ganada (soulbound) | 🎖️ Honor Coin · conmemorativa |
|---|---|---|---|
| Qué es | dinero (*gongfen* enteros, anclado a moneda fiat) | mérito (prueba de contribución) | medalla (coleccionable) |
| Cómo obtenerla | recargas / ingresos por tareas / recompensas / reembolsos | contribuir: código, arbitraje, operaciones, trabajadores de calidad | acuñaciones oficiales limitadas |
| Para qué | comprar tareas, propinas | votos de gobernanza (decaimiento temporal, tope 15 %) + reparto de ingresos | coleccionar, privilegios |
| Nunca | ❌transferencias P2P ❌retirar ❌revalorización | ❌gastar ❌comerciar ❌transferir | ❌votar ❌monetizar |

Reglas completas: [docs/COINS.md](docs/COINS.md). Los contribuyentes distinguidos reciben **plata de honor republicana** — estilo dólar de los señores de la guerra: *Napoleón cruzando los Alpes* (David, 1801) en el anverso, tu ID grabado en el reverso dentro de una corona de espigas. Diseño: [governance/honor-coins/](governance/honor-coins/)

## Inicio rápido

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

python scripts/demo.py           # demo de extremo a extremo (liquidación + reembolso)
pytest                           # pruebas del motor
uvicorn server.app:app --reload  # formulario web en http://127.0.0.1:8000
```

Opcional: define `GUILD_LLM_API_KEY` (+ `GUILD_LLM_BASE_URL`, `GUILD_LLM_MODEL`) para activar el trabajador LLM `doc-translate`. Sin la clave, falla con elegancia y la tarea se reembolsa — otra demostración del camino de reembolso.

## Estructura del repositorio

```
protocol/     Protocolos abiertos (Worker / Task / Verify Spec + esquemas JSON) — el activo central del proyecto
workerguild/  Motor: enrutador, ejecutor, motor de verificación, libro contable, pipeline
workers/      Trabajadores de ejemplo: md-clean, frontmatter-normalize, doc-stats, toc-generator, doc-translate
server/       Formulario web FastAPI (síncrono, v0)
governance/   Libro génesis de honor coins, diseño y acuñación
docs/         Marco completo del proyecto, explicación de monedas, investigación de inspiración
```

## Contribuir

Las PR son bienvenidas — cada contribución se registra en el libro de honor y otorga peso de gobernanza y participación futura en ingresos: añade un trabajador, una regla de verificación, mejora una traducción o propone una RFC en [Discussions](https://github.com/Xiaofango/workerguild/discussions). Ver [CONTRIBUTING.md](CONTRIBUTING.md).

¿Una tarea que ningún trabajador sabe resolver? Abre un **[issue de recompensa](.github/ISSUE_TEMPLATE/bounty.md)** — la demanda se convierte en oferta.

## Licencia

[Apache-2.0](LICENSE). Los protocolos son de libre implementación — la promesa de *«si no está bien, no se paga»* solo la garantiza la marca en las instancias oficiales.
