# Guarded revenue analyst: initial scope

## Goal

Answer revenue and pipeline questions against a fictional dataset, show the SQL and explain the result. The demonstration should make the distinction between a model's proposed query and the guardrails that decide whether a query can run visible.

## Fictional dataset

Generate reproducible, clearly fictional records in a local SQLite database. Include accounts (industry and region), opportunities (stage, owner, amount, close date and created date), and closed-won revenue (amount and booking date). Use fixed random seeds, synthetic names and dates; do not import customer or production data. Store monetary amounts as integer minor units and document the currency. Define stage and date conventions in the dataset documentation.

## Representative questions

1. What was closed-won revenue by month in the most recent year in the dataset?
2. Which regions contributed the most closed-won revenue in that year?
3. How much open pipeline is in each opportunity stage?
4. Which industries have the highest average closed-won deal size?
5. How many opportunities were created each quarter, and how many closed won?

Explain how measures are defined, show empty results honestly and avoid implying causation from an aggregate. Treat pipeline as potential opportunity value, distinct from booked revenue. Fix an explicit as-of date in the demo so results do not drift with the current clock.

## Design direction to validate before implementation

Use a local SQLite file and a separate read-only query connection. Treat the model output and question as untrusted. The execution boundary must independently enforce read-only access and limits; prompting alone is not a security control. Investigate SQLite authorizer callbacks, query budgets, output row and size limits, timeout behavior, and robust SQL parsing or a constrained query interface. Explicitly test side effects, forbidden tables, multiple statements, large or recursive queries, malformed input and attempts to override instructions. Security claims require executable tests, not a checklist.

Build the first deterministic demo and tests without a paid model. A local model or free provider may be an optional adapter after checking availability and current terms. Generated SQL is proposed until it passes validation; return clear refusal or bounded error messages when it does not. No production database, customer data, deployment or external integrations are assumed.

## Evidence and release

Document setup, dataset definitions, safe and rejected queries, limitations and actual test results. Prepare a separate repository when the implementation is ready; defer the recorded walkthrough until the portfolio projects have been built.
