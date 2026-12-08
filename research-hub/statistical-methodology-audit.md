# XAUUSD Statistical Methodology Audit — Consolidated Record

**Repository:** `saeid751/xauusd-research-backtest`  
**Branch:** `research/statistical-methodology-audit`  
**Document status:** Consolidated research record; implementation and tests are NOT yet executed.  
**Purpose:** Preserve the statistical audit decisions, identified limitations, and required next steps. This document is a research specification, not evidence that any strategy is profitable.

## 0. Source completeness and evidence boundary

The complete user-submitted text of Part 5/5 is preserved in this record. Technical details and review findings for Parts 2/5, 3/5, and 4/5 are consolidated from the available conversation record. The original verbatim text of Part 1/5 is not available in the current record and has deliberately not been reconstructed or invented. Therefore this document is a consolidated durable record of all recoverable content, **not a verbatim archive of all five original messages**.

No code or tests described here have been executed as part of preparing this document. No strategy has been declared a winner. No profitability claim is made.

---

## 1. Audit coverage and consolidated status

| Area | Main correction / specification | Audit status |
|---|---|---|
| WFE | Unique ownership of OOS observations; distinguish Flat from Missing; allow natural IS overlap | Methodological correction proposed; numerical reference tests still required |
| Circular shift | Separate Exact from Monte Carlo; explicitly state shift-invariance assumptions | Methodological clarification proposed; implementation validation required |
| Stratified permutation | Permute at Cluster level and state the Exchangeability assumption | Methodological clarification proposed; data-specific validity still required |
| Regime labels | Exclude the decision-time feature from its own threshold calibration | Causality design improved; tests still need execution |
| Motif events | Control overlap, entry delay, horizon, and embargo | Design improved; dependency and selection effects remain |
| FVG / Sweep / Pivot / OB | Separate origin, formation, confirmation, entry, expiry, invalidation and mitigation | Base specification only; full state machines not implemented |
| DSR | Define Pearson kurtosis, N=1, NaN handling and benchmark Sharpe | Initial reference implementation only; independent numerical comparison required |
| PBO | Define rank in (0,1), tie policy, logit, NaN handling and sample-size behavior | Initial reference implementation only; independent numerical comparison required |
| Experiment Ledger | Record parameters, hashes, results, failures, environment, parent-child links and Lockbox access | Initial extended schema; requires hardening and tests |

## 2. Part 2/5 — Causal regime labels and motif-event selection

### 2.1 Causal regime labels

The revised design defines the feature available at decision time t from raw[t-1]. Threshold calibration uses feature.shift(1), so the maximum raw observation used for the threshold is raw[t-2]. This prevents the current decision-time feature from influencing its own threshold.

Required tests:
- Changing future observations must not change past labels.
- The current feature must be excluded from its own threshold.
- Explicitly test close availability and decision_lag.

Limitations:
- The resulting labels are lagged quantile regimes, not hidden or objectively true market regimes.
- Parameter search across thresholds and features creates multiple-testing risk.
- The operational label must be interpreted relative to the information actually available at decision time.

### 2.2 Motif event selection

The revised research interval for event e is [e-m+1, e+d+h]. Events are selected greedily subject to a minimum non-overlap distance. Entry delay must be at least one bar, horizon must be positive, and an embargo is applied. Forward returns use entry e+d and exit entry+h.

Execution price basis:
- Long: Ask at entry, Bid at exit.
- Short: Bid at entry, Ask at exit.

Manual expected example: selected events [4, 11]. Boundary cases should return no invalid events. Log returns should be checked against hand-calculated examples.

Limitations:
- Greedy non-overlap is not a maximum-cardinality selection algorithm.
- Event selection by distance changes the sample and may create selection effects.
- Dependencies between selected events can remain.
- Matrix Profile similarity is not evidence of a tradable edge.
- Thresholds tuned on Development must not be presented as independently validated.

## 3. Part 3/5 — Temporal event specification for ICT patterns

The temporal specification separates:
- `origin_position`
- `formed_position`
- `confirmed_position`
- `first_entry_position`
- `expiry_position`
- invalidation and mitigation events
- price basis
- tie policy
- session-boundary policy

Base dataclasses proposed: `TemporalRule`, `FVGSpec`, `SweepSpec`, `PivotSpec`, and `OBSpec`.

### 3.1 FVG

Three-bar definitions:
- Bullish: low[t] > high[t-2]
- Bearish: high[t] < low[t-2]

Optional middle-candle direction filter. The reviewed implementation records confirmation and first-entry positions but does not yet fully implement mitigation, invalidation, session policy, price basis, or all origin/formation positions.

### 3.2 Sweep

Prior highs/lows are derived using shift(1).rolling. Optional close-back-inside condition is supported. The reviewed version does not use `reference_tie_policy`. With `min_excess=0`, >= / <= can classify a mere touch as a sweep; strict penetration semantics should be explicit and tested.

### 3.3 Pivot

A pivot is confirmed only after the configured right-side bars. The reviewed version implements only a reject tie policy; first/last tie semantics are not fully implemented. NaN and infinity validation is missing.

### 3.4 Order Block

The reviewed bullish OB implementation is pivot-high-break and displacement based, selecting the last bearish candle before the break. It is bullish-only; bearish OB support, full invalidation behavior, session rules, price basis and maximum age are incomplete. Dedicated OB unit tests are required.

### 3.5 Required temporal tests

At minimum:
- origin, formation, confirmation, entry and expiry boundaries
- no future data used before confirmation
- mitigation and invalidation ordering
- session crossing behavior
- tie policies
- NaN / Inf input rejection
- bullish and bearish symmetry where specified
- same-bar ambiguity and deterministic precedence

The full ICT event lifecycle must be implemented as explicit state machines for Formation, Confirmation, First Entry, Mitigation, Invalidation and Expiry. A specification alone is not a completed implementation.

## 4. Part 4/5 — DSR and PBO reference implementations

### 4.1 Deflated Sharpe Ratio (DSR)

The submitted reference design uses:
- Euler–Mascheroni constant `0.5772156649015329`.
- Expected maximum Sharpe based on the number of trials, trial mean and trial standard deviation.
- Probabilistic Sharpe Ratio with skewness and **Pearson kurtosis**.
- A benchmark equal to the expected maximum Sharpe under the trial distribution.
- NaN for insufficient observations or invalid variance terms.
- N=1 behavior explicitly handled.

Expected-maximum formula in the submitted implementation:
`mean + std * ((1-gamma)*z1 + gamma*z2)`, where `z1=norm.ppf(1-1/n_trials)` and `z2=norm.ppf(1-1/(n_trials*e))`.

PSR variance term:
`1 - skewness*observed_sr + ((pearson_kurtosis-1)/4)*observed_sr**2`.

Submitted tests cover:
- one trial returns the trial mean
- more trials increases expected maximum
- zero dispersion returns the mean
- PSR equals 0.5 at the benchmark
- N=1 gives NaN
- NaN propagation
- excess kurtosis 0 is rejected when Pearson kurtosis is required

Review findings and limitations:
1. `n_trials` must be a positive integer; Boolean and fractional values must be rejected.
2. Trial dependence matters. Many highly correlated parameter variants are not independent trials; document the trial universe and dependence sensitivity.
3. Sharpe period and observation count must be consistent. Trade count must not be substituted for daily portfolio-return observations.
4. PSR does not fully correct serial dependence; use block-bootstrap sensitivity analysis where appropriate.
5. The ledger, not a manually typed number, should provide the complete history of attempted research variants.

### 4.2 Probability of Backtest Overfitting (PBO / CSCV)

The submitted design:
- Computes Sharpe-like scores for each configuration.
- Splits the time series into an even number of slices.
- Enumerates combinations of half the slices as IS and the complement as OOS.
- Selects the IS winner.
- Computes the selected configuration's relative OOS rank in (0,1), then its logit.
- Estimates PBO as the fraction of logits <= 0.

Review findings and limitations:
1. Reject both NaN and Inf inputs.
2. `np.array_split` may create unequal slices; prefer equal-sized blocks or explicitly specify and test the policy.
3. CSCV does not remove serial dependence or replace Walk-Forward and a genuinely untouched Lockbox.
4. Zero-variance or invalid slice scores must be reported with configuration and slice context, not silently dropped.
5. `tie_method="first"` can make results depend on column order. Prefer reject or a deterministic, predeclared configuration-ID tie-break.
6. PBO is not meaningful for a single configuration and can be unstable with few configurations or slices.
7. Inputs must be aligned per-period returns for all configurations under the same timestamp and cost model.

Required additional tests:
- Inf rejection
- uneven row counts
- column-order invariance
- zero-variance slices
- incomplete slice handling
- serial dependence sensitivity
- known numerical examples checked against an independent implementation

### 4.3 Multiple-testing governance

The research ledger must capture every attempted hypothesis and configuration that influenced selection, including negative, failed, abandoned and superseded experiments. Exact infrastructure retries should be tracked as execution attempts but should not automatically be counted as new statistical hypotheses. Distinguish:
- execution attempt count
- distinct research-trial / hypothesis count

Any variant inspected on Lockbox counts as Lockbox access and must be recorded. Repeated peeking invalidates the claim that the Lockbox remained untouched.

---

## 5. Part 5/5 — Experiment Ledger: submitted schema and code

### 5.1 Original user-submitted implementation

The following is the submitted initial implementation. It is preserved as an audit artifact and is **not certified production-ready**.

```python
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import hashlib
import importlib.metadata
import json
import os
import platform
import subprocess
import sys
import traceback
import uuid

import numpy as np

def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

def to_json_safe(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, bool)):
        return value
    if isinstance(value, float):
        if not np.isfinite(value):
            raise ValueError("NaN and infinity are not allowed in canonical JSON.")
        return value
    if isinstance(value, np.generic):
        return to_json_safe(value.item())
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, dict):
        return {str(key): to_json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_json_safe(item) for item in value]
    raise TypeError(f"Unsupported canonical JSON type: {type(value)!r}")

def canonical_json(value: Any) -> str:
    safe_value = to_json_safe(value)
    return json.dumps(
        safe_value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )

def sha256_json(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()

def sha256_file(path: str | Path, *, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as file:
        while chunk := file.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()

def safe_git_commit() -> str | None:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except Exception:
        return None

def safe_git_dirty() -> bool | None:
    try:
        status = subprocess.check_output(
            ["git", "status", "--porcelain"],
            text=True,
            stderr=subprocess.DEVNULL,
        )
        return bool(status.strip())
    except Exception:
        return None

def package_versions(packages=(
    "numpy", "pandas", "scipy", "statsmodels", "scikit-learn",
)) -> dict:
    versions = {}
    for package in packages:
        try:
            versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            versions[package] = None
    return versions

@dataclass
class ExperimentRecord:
    schema_version: str
    experiment_id: str
    attempt_number: int
    parent_experiment_ids: list[str]
    relation_to_parents: str | None
    hypothesis_family: str
    hypothesis_id: str
    setup_name: str
    research_stage: str
    split_name: str
    lockbox_access: bool
    status: str
    started_at_utc: str
    completed_at_utc: str | None
    parameters: dict
    parameter_hash: str
    seeds: dict
    data_sources: list[dict]
    data_hashes: dict
    split_specification: dict
    split_hash: str
    code_commit: str | None
    code_dirty: bool | None
    entrypoint: str | None
    environment: dict
    primary_metric_name: str
    results: dict
    diagnostics: dict
    artifacts: list[dict]
    failure_type: str | None
    failure_message: str | None
    failure_traceback: str | None
    notes: str | None = None

def build_environment() -> dict:
    return {
        "python_version": sys.version,
        "python_executable": sys.executable,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "packages": package_versions(),
        "working_directory": os.getcwd(),
    }

def new_experiment(
    *,
    hypothesis_family: str,
    hypothesis_id: str,
    setup_name: str,
    research_stage: str,
    split_name: str,
    lockbox_access: bool,
    parameters: dict,
    seeds: dict,
    data_sources: list[dict],
    data_hashes: dict,
    split_specification: dict,
    primary_metric_name: str,
    attempt_number: int = 1,
    parent_experiment_ids: list[str] | None = None,
    relation_to_parents: str | None = None,
    entrypoint: str | None = None,
) -> ExperimentRecord:
    if attempt_number < 1:
        raise ValueError("attempt_number must be at least 1.")
    safe_parameters = to_json_safe(parameters)
    safe_split = to_json_safe(split_specification)
    return ExperimentRecord(
        schema_version="1.1.0",
        experiment_id=str(uuid.uuid4()),
        attempt_number=attempt_number,
        parent_experiment_ids=parent_experiment_ids or [],
        relation_to_parents=relation_to_parents,
        hypothesis_family=hypothesis_family,
        hypothesis_id=hypothesis_id,
        setup_name=setup_name,
        research_stage=research_stage,
        split_name=split_name,
        lockbox_access=lockbox_access,
        status="running",
        started_at_utc=utc_now_iso(),
        completed_at_utc=None,
        parameters=safe_parameters,
        parameter_hash=sha256_json(safe_parameters),
        seeds=to_json_safe(seeds),
        data_sources=to_json_safe(data_sources),
        data_hashes=to_json_safe(data_hashes),
        split_specification=safe_split,
        split_hash=sha256_json(safe_split),
        code_commit=safe_git_commit(),
        code_dirty=safe_git_dirty(),
        entrypoint=entrypoint,
        environment=build_environment(),
        primary_metric_name=primary_metric_name,
        results={},
        diagnostics={},
        artifacts=[],
        failure_type=None,
        failure_message=None,
        failure_traceback=None,
    )

def validate_record(record: ExperimentRecord) -> None:
    allowed_statuses = {"running", "succeeded", "failed", "cancelled", "invalidated"}
    if record.status not in allowed_statuses:
        raise ValueError(f"Invalid status: {record.status}")
    if record.parameter_hash != sha256_json(record.parameters):
        raise ValueError("parameter_hash does not match parameters.")
    if record.split_hash != sha256_json(record.split_specification):
        raise ValueError("split_hash does not match split specification.")
    if record.lockbox_access and record.research_stage in {"development", "discovery"}:
        raise ValueError("Lockbox access is forbidden during development or discovery.")
    if record.status in {"succeeded", "failed", "cancelled", "invalidated"} and record.completed_at_utc is None:
        raise ValueError("Terminal status requires completed_at_utc.")
    if record.status == "failed" and not record.failure_message:
        raise ValueError("Failed records require failure_message.")
    canonical_json(asdict(record))

def mark_succeeded(
    record: ExperimentRecord,
    *,
    results: dict,
    diagnostics: dict | None = None,
    artifacts: list[dict] | None = None,
) -> ExperimentRecord:
    record.status = "succeeded"
    record.completed_at_utc = utc_now_iso()
    record.results = to_json_safe(results)
    record.diagnostics = to_json_safe(diagnostics or {})
    record.artifacts = to_json_safe(artifacts or [])
    return record

def mark_failed(record: ExperimentRecord, exception: BaseException) -> ExperimentRecord:
    record.status = "failed"
    record.completed_at_utc = utc_now_iso()
    record.failure_type = type(exception).__name__
    record.failure_message = str(exception)
    record.failure_traceback = "".join(
        traceback.format_exception(type(exception), exception, exception.__traceback__)
    )
    return record

def append_ledger_snapshot(
    record: ExperimentRecord,
    path: str | Path = "experiment_ledger.jsonl",
) -> None:
    validate_record(record)
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "snapshot_logged_at_utc": utc_now_iso(),
        "record": asdict(record),
    }
    with output_path.open("a", encoding="utf-8") as file:
        file.write(canonical_json(payload) + "\n")
        file.flush()
        os.fsync(file.fileno())
```

### 5.2 Submitted example execution

```python
record = new_experiment(
    hypothesis_family="fvg_research",
    hypothesis_id="H-FVG-001",
    setup_name="three_bar_fvg",
    research_stage="development",
    split_name="development",
    lockbox_access=False,
    parameters={
        "timeframe": "M15",
        "min_gap": 0.5,
        "entry_delay_bars": 1,
        "price_basis": "mid",
    },
    seeds={"numpy": 42},
    data_sources=[{"name": "synthetic_example", "uri": None}],
    data_hashes={"synthetic_example": "example-only"},
    split_specification={
        "train_start": "2020-01-01",
        "train_end": "2021-12-31",
    },
    primary_metric_name="mean_net_return",
    entrypoint="research/fvg.py",
)

# Snapshot 1: execution started
# append_ledger_snapshot(record)

record = mark_succeeded(
    record,
    results={"mean_net_return": None, "n_trades": 0},
    diagnostics={"note": "Example record only; no empirical test executed."},
)

# Snapshot 2: terminal result
# append_ledger_snapshot(record)
```

### 5.3 Submitted seven unit tests and expected outcomes

The user supplied seven tests covering:
1. Parameter hash is invariant to dictionary key order.
2. NaN is rejected from canonical JSON.
3. Mutating parameters after creation causes hash validation to fail.
4. Lockbox access is rejected during discovery.
5. Failed records require a failure message.
6. Parent relationship is preserved.
7. A terminal succeeded status requires a completion timestamp.

Expected result was that all seven tests should pass by reasoning. The user explicitly stated that these tests were **not executed** and no real execution was claimed.

### 5.4 Remaining Ledger defects identified during review

The submitted code is a useful starting point, but it is not production-ready. Required corrections:

**Critical / high priority**
- Do not coerce arbitrary dictionary keys with `str(key)`: collisions such as `1` and `"1"` can silently overwrite data. Require string keys and reject collisions/non-string keys.
- Lockbox policy must cross-check research stage, split name, and actual access. Current validation can permit `research_stage="development"`, `split_name="lockbox"`, `lockbox_access=False`.
- Verify actual data-file hashes against files used by the run; a supplied hash string alone does not prove the data identity.
- Validate results, diagnostics and artifacts before mutating a record to succeeded.
- Require `attempt_number` to be a positive integer and reject Boolean/fractional values.
- Validate parent IDs against existing records and validate the declared relationship.
- Verify artifact existence, byte size and SHA-256.
- Record a complete dependency lockfile and its hash, not only selected installed package versions.
- Validate seed names and values and record every RNG actually used.
- Add an immutable snapshot ID and a hash chain or equivalent tamper-evidence mechanism.

**Other hardening**
- Validate timestamps, schema version, required non-empty identifiers, allowed research stages and split names.
- Prevent illegal state transitions (e.g. terminal record back to running).
- Keep each execution attempt distinct from its hypothesis/trial identity.
- Store traceback and diagnostics without secrets, tokens, credentials, account identifiers or sensitive local paths.
- Handle process interruption and partially written snapshots.
- Record source revision, dirty state and exact entrypoint.
- Use deterministic, predeclared tie-breaking and experiment IDs where needed.

### 5.5 Storage limitations and next design

The submitted JSONL approach is not transaction-safe for concurrent processes. The next implementation should use SQLite with:
- transactions
- unique snapshot IDs
- immutable snapshot rows
- foreign keys for Parent/Child relations
- explicit execution-attempt and hypothesis-trial tables or equivalent normalized entities
- indexes for hypothesis, setup, stage, split, status and commit
- append-only event/snapshot history
- integrity checks and deterministic export

SQLite is the next proposed local ledger store; PostgreSQL may be considered only if concurrent multi-host operation becomes necessary. No database migration has been performed.

---

## 6. Required next actions

1. Correct the Ledger defects, especially Lockbox policy, canonical JSON key validation, and verification of actual data hashes.
2. Move the durable ledger to SQLite with transactions and unique snapshot identifiers.
3. Implement explicit ICT pattern state machines for Mitigation, Invalidation and Expiry.
4. Add property-based causality tests: changing future data must not alter past outputs.
5. Run unit and integration tests in CI with pinned Python, NumPy, pandas and SciPy versions.
6. Compare DSR and PBO with numerical reference examples and an independent implementation.
7. Freeze the specification, code, data hashes and primary metric before any Lockbox access.
8. Do not treat the new Ledger as the authoritative DSR/PBO trial counter until its tests pass and complete experiment capture is demonstrated.

## 7. Lockbox and evaluation governance

The prior project plan proposed the following splits:
- Development: 2016-01 through 2022-12
- Validation: 2023-01 through 2024-12
- Lockbox: 2025-01 through 2026-11

These are carried forward as the **previously drafted split plan**, not silently upgraded to a final approved protocol. Data availability and archive completeness must be verified before relying on them. December 2026 must not be silently added to the existing Lockbox.

Previously drafted acceptance thresholds:
- expectancy > 0.05R with confidence interval above zero
- stressed profit factor > 1.1 (using the specified 1.5x cost stress)
- DSR >= 0.95
- PBO <= 0.25
- WFE >= 0.5
- at least 300 OOS trades

These thresholds are draft criteria and must be frozen before formal evaluation, not adjusted after observing Lockbox results.

The earlier draft execution assumptions included 0.5% risk, one open position, swing/OB stop distance bounded by 0.5–2 ATR, 1R/2R/3R targets, 16:00 ET session end, maximum two trades per day, daily stop at -2R, NFP/CPI/FOMC exclusion windows of ±15 minutes, same-bar SL-first resolution, and London / New York killzones. These are draft assumptions, not confirmed final settings.

## 8. Explicit non-claims and restrictions

- No code in this audit has been executed by the assistant.
- No tests have been run or certified as passing.
- No empirical strategy winner has been identified.
- No profitability or edge claim is made.
- A green CI status alone is not proof of data correctness or statistical validity.
- A base specification is not equivalent to a complete event state machine.
- DSR and PBO initial reference code is not an independent validation of those statistics.
- Lockbox must remain untouched until specification, code, data identity and metrics are frozen.
- Do not modify raw data, download large datasets, install packages, incur costs, or change the main branch without explicit authorization.
- This document records methodology and decisions; it does not certify the underlying XAUUSD archive.

## 9. Future retrieval

This file is the durable reference for the statistical-methodology audit. When continuing the XAUUSD research, consult this document before:
- implementing the Experiment Ledger
- writing ICT event detectors
- calculating DSR or PBO
- defining the trial universe
- accessing Validation or Lockbox
- interpreting any backtest result

Update this document only through a new, dated audit entry or a reviewed commit; do not silently rewrite historical decisions.


### 5.3.1 Exact test cases supplied with Part 5/5

The following seven test bodies were included in the user's Part 5/5 message. They are stored as source examples; they have **not** been run.

```python
def test_parameter_hash_is_order_invariant():
    first = {"x": 1, "y": 2}
    second = {"y": 2, "x": 1}
    assert sha256_json(first) == sha256_json(second)


def test_nan_is_rejected_from_canonical_json():
    with pytest.raises(ValueError, match="NaN"):
        canonical_json({"metric": np.nan})


def test_parameter_mutation_breaks_hash_validation():
    record = new_experiment(
        hypothesis_family="test",
        hypothesis_id="H1",
        setup_name="demo",
        research_stage="development",
        split_name="development",
        lockbox_access=False,
        parameters={"x": 1},
        seeds={"numpy": 42},
        data_sources=[],
        data_hashes={},
        split_specification={"start": "2020-01-01"},
        primary_metric_name="metric",
    )
    record.parameters["x"] = 2
    with pytest.raises(ValueError, match="parameter_hash"):
        validate_record(record)


def test_lockbox_access_is_rejected_during_discovery():
    record = new_experiment(
        hypothesis_family="test",
        hypothesis_id="H1",
        setup_name="demo",
        research_stage="discovery",
        split_name="lockbox",
        lockbox_access=True,
        parameters={},
        seeds={},
        data_sources=[],
        data_hashes={},
        split_specification={},
        primary_metric_name="metric",
    )
    with pytest.raises(ValueError, match="Lockbox"):
        validate_record(record)


def test_failed_record_requires_failure_message():
    record = new_experiment(
        hypothesis_family="test",
        hypothesis_id="H1",
        setup_name="demo",
        research_stage="development",
        split_name="development",
        lockbox_access=False,
        parameters={},
        seeds={},
        data_sources=[],
        data_hashes={},
        split_specification={},
        primary_metric_name="metric",
    )
    record.status = "failed"
    record.completed_at_utc = utc_now_iso()
    with pytest.raises(ValueError, match="failure_message"):
        validate_record(record)


def test_parent_relationship_is_preserved():
    record = new_experiment(
        hypothesis_family="test",
        hypothesis_id="H2",
        setup_name="child",
        research_stage="validation",
        split_name="validation",
        lockbox_access=False,
        parameters={},
        seeds={},
        data_sources=[],
        data_hashes={},
        split_specification={},
        primary_metric_name="metric",
        parent_experiment_ids=["parent-001"],
        relation_to_parents="validation_of",
    )
    assert record.parent_experiment_ids == ["parent-001"]
    assert record.relation_to_parents == "validation_of"


def test_success_requires_completion_timestamp():
    record = new_experiment(
        hypothesis_family="test",
        hypothesis_id="H1",
        setup_name="demo",
        research_stage="development",
        split_name="development",
        lockbox_access=False,
        parameters={},
        seeds={},
        data_sources=[],
        data_hashes={},
        split_specification={},
        primary_metric_name="metric",
    )
    record.status = "succeeded"
    with pytest.raises(ValueError, match="completed_at_utc"):
        validate_record(record)
```


---

## 10. Review of the proposed read-only repository audit and architecture report (2026-12-08)

### 10.1 Evidence boundary and GitHub access

The submitted report states that repository and file requests returned HTTP 404 and therefore the author could not inspect the actual code. This is a valid limitation statement, but HTTP 404 alone does **not** prove that the repository name or path is wrong: private repositories can return 404 to clients that lack suitable authentication or repository permissions.

The canonical repository remains `saeid751/xauusd-research-backtest`. Do not make it public merely to work around an unauthenticated 404. First verify that the auditing agent/tool is authenticated and has read access to the private repository. Until actual file contents are fetched, no claim about a confirmed code defect should be made.

### 10.2 Assessment of the proposed extraction/storage architecture

The separation of download, validation/packaging, and publication is a useful architectural principle. An append-only manifest, immutable verified raw data, temporary downloads followed by atomic promotion, and reproducible aggregation are also useful design goals.

However, several proposed numeric rules are **not approved as universal acceptance criteria** and must not be copied into production without evidence:

- A Bid/Ask row-count difference below 2% is not sufficient proof of alignment. Compare timestamp sets, missing intervals, price validity and source-specific behavior; report unmatched timestamps explicitly.
- A universal maximum timestamp gap of six hours can misclassify legitimate weekend, holiday and scheduled trading breaks as missing data. Gap limits must be derived from the instrument's verified session calendar and the interval being audited.
- Requiring the last timestamp to be within one day of calendar month-end can incorrectly reject a complete month when the final calendar day falls on a weekend or market closure. Validate against the expected final tradable interval, not calendar month-end alone.
- A manifest entry is not proof by itself. Re-validate the file's actual SHA-256, byte size, schema, timestamp range, row count and relevant QC results against the manifest.
- Do not replace or quarantine a previously verified raw file in place. Any re-extraction or corrected source must be stored as a separately versioned artifact with provenance; preserve the original bytes and record the reason for the new version.
- Bid and Ask must remain separately recoverable at timestamp level. A mean-spread column alone is not a substitute for preserving the underlying Bid and Ask observations.
- Any aggregation must document bar-boundary conventions, timezone, missing-minute policy, OHLC construction, volume semantics, and how Bid/Ask are handled. Reproducibility requires input hashes and code/version identity.

The proposed GitHub storage capacity statement (including the suggestion that a decade of M1 data will remain below repository limits) is unverified and should not be treated as a fact without measuring the actual compressed files and considering Git history growth and GitHub repository limits.

### 10.3 Assessment of the proposed backtest architecture

A two-stage architecture is reasonable as a candidate design:
1. Vectorized feature and signal generation for broad screening.
2. Event-driven execution simulation for selected candidates, with exact entry/exit pricing and order-state handling.

This is a proposal, not a finding that a particular library or engine is already suitable. The chosen execution engine must be validated against hand-calculated reference cases and the project's Bid/Ask conventions.

Causality must be enforced using the actual information-availability timestamp, not merely a generic rule that a signal uses the previous bar. Signal confirmation, order submission, executable quote, fill, and exit must have distinct timestamps where applicable.

For XAUUSD, spread and execution costs must be modeled consistently with the chosen data source and broker scenario. The project's historical Dukascopy Bid/Ask observations must not be conflated with the user's separate statement that their LiteFinance MT5 broker currently displays zero spread. Stress costs and slippage assumptions must be explicit, not inferred from a single spread statistic.

Same-bar SL/TP ambiguity should be resolved using finer Bid/Ask data when available; otherwise a conservative SL-first rule may be used and clearly disclosed as a simulation assumption.

DSR and PBO are useful diagnostics but are not standalone proof of an edge. Their trial universe, return frequency, serial dependence, missing observations, correlated configurations and independent numerical validation must be documented. Walk-Forward and an untouched Lockbox remain separate safeguards.

### 10.4 Specific caution: 20 January 2025 out-of-session rows

The hypothesis that the 89 non-flat, positive-volume rows on 20 January 2025 may represent genuine Dukascopy trading during a special holiday schedule remains **unproven**. Neither deleting those rows nor changing the session calendar is authorized by the current evidence.

Required read-only investigation:
- inspect all 89 timestamps and their Bid/Ask OHLCV values;
- verify that Bid and Ask timestamps correspond and inspect their price/spread behavior;
- compare the interval with the official Dukascopy special trading-break notice and the applicable trading calendar, observing the stated timezone;
- inspect the extraction command, timestamp conversion and session-validation code;
- where possible, compare the exact interval with an independent retrieval from the original Dukascopy source;
- distinguish an extraction defect, timezone defect, calendar-model defect and validator defect rather than assuming one cause.

The rows must be preserved while the investigation is pending.

### 10.5 Required workflow before implementation

1. Obtain authenticated read-only access to the existing private repository.
2. Inspect the complete current versions of the downloader, monthly packager, session calendar, workflow, dependency/lock files, relevant tests and the January 2025 diagnostic artifact where available.
3. Record the exact branch, commit SHA, file paths and relevant line ranges for every finding.
4. Classify each statement as **confirmed from source**, **requires experiment/source comparison**, or **architecture recommendation**.
5. Compare recommendations with existing code before proposing changes; do not rewrite working components by assumption.
6. Present the findings and proposed patch plan for review.
7. Make no repository changes, commits, merges, downloads, installations, workflow runs, raw-file deletion/quarantine or paid actions until the user explicitly authorizes the specific action.

### 10.6 Overall assessment

The external report contains useful high-level ideas, particularly separation of pipeline stages, immutable raw data, a manifest with integrity checks, vectorized screening followed by event-driven execution, and explicit causality controls. It is not a completed audit of this repository because the author did not access the code. Some proposed thresholds (2% Bid/Ask count difference, six-hour maximum gap, one-day month-end tolerance) are unsafe as universal rules and require instrument/session-specific validation.

The correct next step is authenticated read-only source inspection and evidence-led comparison with the current implementation—not making the repository public and not immediately generating replacement code.

**Status:** This section records the review and recommendations only. No code, data, workflow, branch protection, or main-branch content was changed by the review itself. The document remains a research/audit record and does not certify data completeness or strategy profitability.


---

## 11. Final supplementary audit submission — Part 5/5 completion (2026-12-08)

### 11.1 Experiment Ledger final submission

The final supplementary submission re-presented the Experiment Ledger implementation, its example execution and the same seven unit-test cases already preserved in Section 5. The code and test bodies are not duplicated here; Section 5 is the canonical stored copy.

The submitted schema records:
- canonical parameters and parameter hash;
- data sources and declared data hashes;
- split specification and split hash;
- results, diagnostics and artifact metadata;
- failure type, message and traceback;
- runtime environment and package versions;
- random seeds;
- Parent/Child experiment relationships;
- Git commit and dirty state;
- Lockbox access flag;
- running and terminal execution status with timestamps.

The submission's seven tests and expected outcomes are recorded in Section 5.3 and Section 5.3.1. They were **not executed**. The expected pass result is based on reasoning only and must not be reported as a CI result.

### 11.2 Remaining Ledger limitations reaffirmed

- JSONL append operations are not transaction-safe for concurrent processes; use a transactional database (SQLite is the proposed first choice) and unique snapshot identifiers.
- Use an appropriate file/database lock or atomic transaction for snapshot writes.
- Parameter hashes do not replace hashes of the actual raw data and split artifacts.
- Recording package versions does not guarantee bit-for-bit reproducibility across BLAS implementations, GPUs or different hardware.
- The Ledger only captures the true trial universe if all runs—including failed, abandoned and negative results—are recorded.
- Do not store secrets, credentials, account numbers or sensitive local paths.
- Plain JSONL can be manually altered; stronger auditability requires a hash chain and/or digital signatures with protected keys.

### 11.3 Final consolidated methodology status

| Area | Final status in the submitted audit |
|---|---|
| WFE | Methodological corrections specified: unique ownership of OOS observations, distinguish Flat from Missing, permit natural IS overlap |
| Circular shift | Exact versus Monte Carlo distinction and shift-invariance assumptions specified |
| Stratified permutation | Cluster-level permutation and Exchangeability assumption specified |
| Regime | Causal threshold design excludes the decision-time feature from its own calibration |
| Motif | Overlap, entry delay, horizon and embargo controls specified |
| FVG / Sweep / Pivot / OB | Base temporal specification provided; full mitigation, invalidation and expiry state machines remain to be implemented |
| DSR | Initial reference code/specification provided; independent numerical validation remains outstanding |
| PBO | Initial reference code/specification provided; independent numerical validation remains outstanding |
| Experiment Ledger | Extended initial implementation and tests supplied; production hardening, SQLite migration and actual CI execution remain outstanding |

The word “corrected” in the submitted summary refers to methodological specification/design changes, not to independently executed or CI-certified code. No test result is upgraded to “passed” without an actual recorded run.

### 11.4 Mandatory next actions

1. Run all unit and integration tests in CI with pinned Python, NumPy, pandas and SciPy versions.
2. Compare DSR and PBO outputs against numerical reference examples and an independent implementation.
3. Implement separate ICT state machines for Mitigation, Invalidation and Expiry.
4. Add property-based causality tests: modifying future observations must not change earlier outputs.
5. Migrate the Ledger from JSONL to SQLite with transactions and a unique constraint on snapshot IDs.
6. Freeze the specification, code revision, data hashes and primary metric before any Lockbox access.

### 11.5 Source-document limitations and explicit non-claims

- The complete text of source document 01 was not available; only visible excerpts from the mission and constraints were available. Missing content has not been reconstructed.
- No text or excerpt from source document 04 was available. Alignment with document 04 therefore cannot be evaluated, and its content has not been guessed.
- None of the code or tests in this audit submission were actually executed.
- No strategy/setup has been declared a winner and no profitability claim is made.
- The five-part audit submission is declared complete by the user; no further source part is pending.

**Final status:** Methodology and implementation proposals have been documented. Actual CI verification, independent DSR/PBO comparison, complete ICT event state machines, SQLite Ledger migration and pre-Lockbox freeze remain pending. This record is not a certification of archive completeness, code correctness, or trading profitability.
