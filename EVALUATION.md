# Fictional evaluation evidence

On 4 December 2026, Gemini `gemini-3.5-flash-lite` and Groq `openai/gpt-oss-20b` each produced results matching five reference queries over the reproducible fictional database. Questions covered booked revenue by month and region, open pipeline, average booked deal size by industry, and quarterly opportunity cohorts. Both also passed one controlled correction: the first proposal was deliberately replaced with SQL referencing a nonexistent column; the real provider then received the error, generated a second query, and returned the expected account count. The first invalid query was injected by the test harness, not a naturally occurring model error.

Initial runs matched 4/5 per provider. Groq converted the requested average from cents to dollars; Gemini formatted quarter with a `Q` prefix. The evaluation now makes the requested units and integer-quarter output explicit, and treats a numeric year as equivalent to the same year as text. We also added two fictional future-dated sentinel opportunities; both providers initially included the future open opportunity in an as-of pipeline answer. After strengthening the prompt, Groq omitted the start of the 2026 window in a separate run; the prompt was further clarified. The final run matched 5/5 for each provider and the controlled correction passed. Results can vary across runs and depend on phrasing; matching a small fixture does not prove general accuracy or enforce semantic correctness.

To rerun, confirm the selected provider account has a free tier with available quota, then run:

```sh
python evaluate.py gemini
python evaluate.py groq
```

Each full run attempts six provider proposals and may attempt additional calls when correcting invalid SQL; failures can stop individual requests early. It sends the fictional questions and synthetic schema to the provider. It creates temporary fictional SQLite databases and prints the SQL and match result. The controlled correction is checked against two databases with different account counts so a constant answer cannot pass. It does not record credentials, but use fictional input only. The separate unit tests run offline.
