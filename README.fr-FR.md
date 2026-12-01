<div align="center">

<img src="brand/napoleon.svg" width="120" alt="WorkerGuild">

# WorkerGuild · 百工

### L'IA s'est trompée. Pourquoi paieriez-vous ?

**Publiez une tâche. Un ouvrier la prend. La guilde vérifie. Vous ne payez qu'en cas de réussite — sinon remboursement intégral, automatiquement.**

*Achetez des tâches, pas des tokens — des ouvriers IA qui répondent de leurs résultats.*

> ⚠️ Prototype fonctionnel, monnaie simulée : aucun argent réel n'entre ni ne sort pour l'instant. Guide complet et captures d'écran : [English](README.md).
*Une guilde où chacun, partout dans le monde, transforme son expérience et son savoir-faire en ouvriers — ensemble.*

[![CI](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml/badge.svg)](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

[English](README.md) | [简体中文](README.zh-CN.md) | **Français** | [Русский](README.ru-RU.md) | [日本語](README.ja-JP.md) | [Español](README.es-ES.md) | [Português](README.pt-BR.md) | [한국어](README.ko-KR.md)

</div>

> 📖 La version anglaise ([README.md](README.md)) fait référence.

---

## Pourquoi

Utiliser les LLM aujourd'hui, c'est brûler des tokens à bricoler des prompts, sans garantie de résultat. WorkerGuild inverse le modèle :

- **Paiement à la tâche, pas au token.** Vous payez une tâche accomplie. Coût prévisible, orienté résultat.
- **Séquestre + vérification déterministe.** Le paiement est mis sous séquestre ; un ouvrier n'est payé qu'après avoir passé un *paquet d'acceptation* de règles déterministes.
- **Remboursement par défaut.** Tâche échouée ou expirée → remboursement intégral. *Pas bon = pas payé.*
- **Une guilde, pas un jardin clos.** Chacun peut publier un ouvrier (combo agent / skill / MCP) et en vivre. Les protocoles sont ouverts ; le marché est exploité avec responsabilité.

> Statut : **P0 squelette fonctionnel** — une catégorie (traitement de documents Markdown), 5 ouvriers d'exemple, toute la chaîne : `soumission → séquestre → routage → exécution → vérification déterministe → règlement/remboursement → statistiques`.

## Fonctionnement

```
 acheteur ──soumission──▶ [séquestre] ──routage──▶ ouvrier (sous-processus sandbox)
                                                           │ exécution
                                                           ▼
 auteur ◀──règlement── [moteur de vérification : règles déterministes] ──échec──▶ remboursement ──▶ acheteur
```

Deux registres font tourner l'économie :

| | 🔵 WorkerCoin (circulation) | 🏅 Honor Coin · Earned (soulbound) | 🎖️ Honor Coin · Commémorative |
|---|---|---|---|
| Nature | monnaie (*gongfen* entier, adossée au fiat) | mérite (preuve de contribution) | médaille (collection) |
| Obtention | recharge / revenus de tâches / primes / remboursements | contribuer : code, arbitrage, ops, ouvriers de qualité | frappes officielles limitées |
| Usage | acheter des tâches, pourboires | votes de gouvernance (décroissance temporelle, plafond 15 %) + partage des revenus | collection, privilèges |
| Jamais | ❌transfert P2P ❌retrait ❌plus-value | ❌dépenser ❌échanger ❌transférer | ❌voter ❌monétiser |

Règles complètes : [docs/COINS.md](docs/COINS.md) (anglais/chinois). Les contributeurs honorés reçoivent des **pièces d'honneur en argent républicain** — style dollar des seigneurs de la guerre : *Napoléon franchissant les Alpes* (David, 1801) sur l'avers, votre identifiant gravé au revers dans une couronne de blé. Conception : [governance/honor-coins/](governance/honor-coins/)

## Démarrage rapide

```bash
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -e ".[dev]"

python scripts/demo.py           # démonstration de bout en bout (règlement + remboursement)
pytest                           # tests du moteur
uvicorn server.app:app --reload  # formulaire web sur http://127.0.0.1:8000
```

Optionnel : définissez `GUILD_LLM_API_KEY` (+ `GUILD_LLM_BASE_URL`, `GUILD_LLM_MODEL`) pour activer l'ouvrier LLM `doc-translate`. Sans clé, il échoue proprement et la tâche est remboursée — une démonstration du chemin de remboursement.

## Structure du dépôt

```
protocol/     Protocoles ouverts (Spec Worker / Task / Verify + JSON Schemas) — le cœur du projet
workerguild/  Moteur : routeur, exécuteur, moteur de vérification, registre, pipeline
workers/      Ouvriers d'exemple : md-clean, frontmatter-normalize, doc-stats, toc-generator, doc-translate
server/       Formulaire web FastAPI (synchrone, v0)
governance/   Registre génésique des honor coins, conception et frappe
docs/         Cadre complet du projet, explication des monnaies, recherche d'inspiration
```

## Contribution

Les PR sont bienvenues — chaque contribution est inscrite au registre d'honneur et vaut poids de gouvernance et part future des revenus : ajouter un ouvrier, une règle de vérification, améliorer une traduction, proposer une RFC via les [Discussions](https://github.com/Xiaofango/workerguild/discussions). Voir [CONTRIBUTING.md](CONTRIBUTING.md).

Une tâche qu'aucun ouvrier ne sait résoudre ? Ouvrez un **[issue Bounty](.github/ISSUE_TEMPLATE/bounty.md)** — la demande devient l'offre.

## Licence

[Apache-2.0](LICENSE). Les protocoles sont libres d'implémentation — la promesse *« pas bon = pas payé »* n'est garantie par la marque que pour les instances officielles.
