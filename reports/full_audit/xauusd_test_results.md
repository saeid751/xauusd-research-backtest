# XAUUSD full data pipeline - test results

- Run (UTC): 2026-12-13T17:38:45Z
- Command: `python3 -m pytest tests/test_xauusd_full_pipeline.py -q`
- Result: 8 passed, 13 warnings

```

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
8 passed, 13 warnings in 0.53s
```

## Coverage

- M5 aggregation: validator (integer period key) and builder (resample) produce identical bars.
- MN1: one bar at the UTC month start.
- W1: Monday 00:00 UTC anchoring.
- Incomplete bar: a 3-of-5-minute bar is flagged incomplete and is not filled.
- Gap classification: weekend, intraday break and holiday cases.
- Month alignment: a row outside the calendar month is rejected.
