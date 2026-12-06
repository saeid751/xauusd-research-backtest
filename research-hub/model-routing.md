# AI Model Routing and Independent Review

**Purpose:** Route each task to a model suited to the task, preserve free quotas, and avoid treating model consensus as evidence.

## Operating roles

- **GPT-6 (ChatGPT):** project orchestrator; maintains requirements, resolves contradictions, designs the end-to-end research plan, checks whether claims are supported, and integrates reviews.
- **Independent coding reviewer:** audits Python/SQL/YAML, data parsers, resampling, tests, and reproducibility.
- **Quant/statistics reviewer:** audits hypotheses, backtest design, leakage, multiple testing, robustness, uncertainty, and performance metrics.
- **Adversarial reviewer:** actively searches for counterexamples, hidden assumptions, data defects, and ways a strategy could fail live.
- **Documentation/research assistant:** summarizes official data-source documentation, licensing, instrument specifications, and methodology papers with citations.

## Candidate models previously available to the user

The user previously listed these model labels:
- `claud-haiku-5.5`
- `gpt-6.2-astra`
- `gpt-6-luna`
- `grok-4.7`
- `glm-5.3-fl`

The labels and availability may change. Do not assume a model is currently selectable, has a particular tool, or is best at a task without checking the current model menu/provider information.

## Provisional routing (must be benchmarked)

| Task | Primary candidate role | Independent reviewer |
|---|---|---|
| Project planning and integration | GPT-6 | Model Council when a high-impact decision needs multiple perspectives |
| Python/data engineering | strongest available coding model, benchmark first | a second model reviews code and edge cases |
| Quant/statistical methodology | strongest reasoning/statistics model, benchmark first | adversarial reviewer checks leakage and multiple testing |
| Market/source documentation | fast economical model for extraction/summarization | GPT-6 verifies against official source |
| Strategy rule formalization | reasoning model | second model checks ambiguity and look-ahead risk |
| Final performance interpretation | GPT-6 integrates | independent quant review; no model vote substitutes for data |

Do not permanently assign a candidate by brand reputation alone. Run a small fixed benchmark of representative tasks and score:
1. correctness against a known answer/test;
2. code execution/test pass rate;
3. missed edge cases;
4. unsupported claims;
5. latency and free quota cost.

Record benchmark date, exact model label/version, prompt, output, score, and selected role in this file or a dated report.

## Model Council and Auto

The user previously reported seeing **Model Council** and **Auto**:
- Use Model Council selectively for consequential architecture, code, and statistical audits where diverse independent reasoning adds value.
- Use Auto or a single selected model for routine work when it is sufficient and more quota-efficient.
- Do not spend multiple models on trivial tasks or ask them all the same broad question without a defined evaluation rubric.

## Review protocol

For critical code:
1. one model writes or proposes the implementation;
2. a different model reviews it without being told the desired conclusion;
3. run deterministic unit/integration tests;
4. compare actual outputs to expected invariants;
5. record unresolved disagreements.

For strategy research:
1. one model formalizes the hypothesis and rules;
2. another searches for ambiguity, leakage, and failure modes;
3. code the exact rules;
4. evaluate on historical data only after data gates pass;
5. statistical tests and out-of-sample evidence decide, not AI preference.

## Security and cost

Never provide API keys, passwords, private tokens, broker credentials, or personal account identifiers to an AI model. Use authorized connectors/secrets. Preserve free quotas by routing only tasks that benefit from a second opinion.