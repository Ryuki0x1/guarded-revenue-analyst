<div align="center">

![Guarded Revenue Analyst](https://capsule-render.vercel.app/api?type=waving&color=0:1C63A0,100:77438C&height=190&section=header&text=Guarded%20Revenue%20Analyst&fontSize=36&fontColor=ffffff&fontAlignY=38&animation=fadeIn)

**Revenue questions, inspectable SQL, and a read-only execution boundary.**

[![Tests](https://github.com/Ryuki0x1/guarded-revenue-analyst/actions/workflows/tests.yml/badge.svg)](https://github.com/Ryuki0x1/guarded-revenue-analyst/actions/workflows/tests.yml)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-425b7a?style=flat-square&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-425b7a?style=flat-square&logo=sqlite&logoColor=white)
![Data: fictional](https://img.shields.io/badge/Data-fictional-425b7a?style=flat-square)

[Try it](#try-it-locally) · [Query path](#query-path) · [Safety and limits](#safety-and-limits) · [AI agent prompt](#use-with-your-ai-agent)

</div>

# Guarded revenue analyst

Ask how much open pipeline is in each stage. The analyst runs a checked SQL query against fictional revenue data and shows the query, rows, and explanation. The offline demo needs only Python.

## Query path

```mermaid
flowchart LR
  Q[Question] --> P[Offline templates or optional cloud model]
  P --> G[Read-only SQL guard]
  G -->|Allowed| D[(Fictional SQLite)]
  G -->|Rejected| E[Error without execution]
  D --> R[SQL, results and explanation]
```

## Try it locally

The example below renders the real offline CLI result for a fictional revenue database. It shows the generated SQL and all three returned rows.

![Rendered fictional CLI output showing SQL and pipeline by stage](https://raw.githubusercontent.com/Ryuki0x1/readme-screenshots/main/revenue-analyst-query.png)

Requires Python 3.11 or newer. From this directory:

```sh
python analyst.py seed
python analyst.py ask "how much open pipeline is in each opportunity stage?"
```

Run `python analyst.py examples` for supported offline questions or `python -m unittest -v` for the checks. To submit SQL directly, use `python analyst.py ask --sql "SELECT region, count(*) AS accounts FROM accounts GROUP BY region"`.

`seed` creates `revenue_demo.db` once. Use `--db` before the subcommand to select another path. The fictional snapshot uses a fixed seed, an as-of date of 2026-12-31, and USD cents. Open opportunities are Discovery, Qualified, or Proposal. Bookings use the close date of closed-won opportunities. The snapshot has no historical stage transitions.

## Optional model providers

The offline planner accepts the names printed by `examples` and a few documented question variants; it rejects unsupported questions rather than inventing an answer. For broader questions, create `.env.local` in this folder from `.env.example` and add `GEMINI_API_KEY` or `GROQ_API_KEY`. Run `python analyst.py ask "Which regions have the most booked revenue?" --provider gemini` (or `--provider groq`). The question and schema are sent to the chosen cloud provider; use fictional inputs only. The file is Git-ignored; do not paste keys into chat or commit them. Confirm your provider account and selected model have a free quota and no paid billing before use; the application cannot verify billing status. Gemini is the primary option; Groq is an explicit backup, never an automatic fallback.

Model proposals receive the same guard checks as direct SQL. The model receives at most one correction attempt for a SQL syntax or schema error; policy denials are not retried. On 4 December 2026, Gemini (`gemini-3.5-flash-lite`) and Groq (`openai/gpt-oss-20b`) each matched five fictional question results against reference queries. Each also corrected a deliberately invalid first SQL proposal in a controlled test. Earlier Gemini Flash and Flash-Lite models returned HTTP 503; the successful model is a different Flash-Lite version. See [EVALUATION.md](EVALUATION.md) for method and limitations.

## Use with your AI agent

Clone this repository, open it in your agent, and paste:

```text
Help me set up and use https://github.com/Ryuki0x1/guarded-revenue-analyst for my goal: [describe your goal]. Read the README, scope, and repository instructions first. Check the environment, run the offline tests and fictional examples, and explain the SQL guard and its limits. Default to fictional data and the offline planner. Ask before using a cloud provider, sending data externally, or using a different database. Never request secrets in chat or commit them; check provider pricing before any API use. Explain what was verified.
```

## Safety and limits

The guard requires a single statement starting with SELECT, opens the database in SQLite `mode=ro`, denies all authorizer actions except selected reads and functions, and enforces query time, SQL length, result row, column and byte limits. `execute()` rejects multiple statements. Tests cover writes, schema introspection, unknown functions, recursive queries, excessive work, truncation and unsupported prompt-injection text. The controls are defense in depth, not a hardened public multi-tenant sandbox: the time limit is approximate, and the process still has the user's OS permissions. Only use a trusted local database with the documented schema; do not expose this demo directly to the internet or use customer data.

The results are generated from the fixture, not business records. The template explanation identifies the measure and date scope. For provider-generated and direct SQL, a deterministic explanation reports the row count and up to five returned rows, flags truncation or shortened text, and reminds you to check SQL, units and filters. It does not infer business meaning or guarantee that the SQL matches the question; check SQL and results manually.

## Status

This is a local demonstration. Both cloud providers were tested with fictional data; deployment has not been verified. The walkthrough video remains deferred. See [SCOPE.md](SCOPE.md) for the project goal.

![Decorative wave](https://capsule-render.vercel.app/api?type=waving&color=0:1C63A0,100:77438C&height=90&section=footer)
