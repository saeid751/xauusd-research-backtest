# AI Model Routing and Independent Review

**Purpose:** Route each task to a model suited to the task, preserve free quotas, and avoid treating model consensus as evidence.

## Operating roles

- **GPT-6 (ChatGPT):** project orchestrator; maintains requirements, resolves contradictions, designs the end-to-end research plan, checks whether claims are supported, and integrates reviews.
- **Independent coding reviewer:** audits Python/SQL/YAML, data parsers, resampling, tests, and reproducibility.
- **Quant/statistics reviewer:** audits hypotheses, backtest design, leakage, multiple testing, robustness, uncertainty, and performance metrics.
- **Adversarial reviewer:** actively searches for counterexamples, hidden assumptions, data defects, and ways a strategy could fail live.
- **Documentation/research assistant:** summarizes official data-source documentation, licensing, instrument specifications, and methodology papers with citations.

## Initial candidate assignments

The user previously listed these model labels. The following is an **initial routing hypothesis**, not a claim that these models have been benchmarked or that their current versions are available. Confirm the exact model/version in the selector before use and update this table from measured results.

| Model label previously supplied | Initial task assignment | Required validation |
|---|---|---|
| `gpt-6.2-astra` | Quantitative reasoning, research architecture, statistical methodology | Test on known statistical/backtest design cases |
| `glm-5.3-fl` | Python/data engineering and implementation candidate | Run parser, resampling, edge-case and unit-test tasks |
| `grok-4.7` | Adversarial review; challenge assumptions and search for failure modes | Score useful counterexamples and factual accuracy |
| `claud-haiku-5.5` | Fast documentation extraction, concise summaries, routine low-cost checks | Check citation fidelity and missed constraints |
| `gpt-6-luna` | Independent second opinion and cross-check of reasoning | Compare with a blinded review rubric |
| **GPT-6 (ChatGPT)** | Chief architect, orchestrator, requirements owner, final synthesis | Verify every material claim against files, code, tests, or sources |

These assignments are provisional. Do not send sensitive credentials or private keys to any model. If the benchmark shows a different model performs better for a role, update the assignment and preserve the benchmark record.

## Benchmark before permanent selection

Run a small fixed benchmark of representative tasks and score:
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