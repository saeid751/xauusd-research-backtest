# XAUUSD verification checks

## Scope

This document records the verification controls used for the XAUUSD staged repair audit.

## Counts used

- `v3_manifest_month_count`: **142**
- `bid_sha256_match`: **142**
- `ask_sha256_match`: **142**
- `bid_ask_timestamp_matched_pairs`: **142**
- `bid_total_rows`: **5192118**
- `ask_total_rows`: **5192118**
- `stage2_incomplete_count`: **44**
- NOT_VERIFIED in CLEAN dataset: **95**
- NOT_VERIFIED review list length: **96**

## Why the dataset has NOT_VERIFIED = 95 and the review list has 96 months

- The pre-launch NOT_VERIFIED review list in `scripts/xauusd_not_verified_95_review.py` has **96 months** (2003-05 to 2011-04).
- The CLEAN V3 dataset has NOT_VERIFIED = **95 months** (2003-05 to 2011-03).
- The difference is month **2011-04**: in the CLEAN dataset it is INCOMPLETE (a launch transition month), not NOT_VERIFIED.
- So the review list is one month longer than the dataset classification, and both numbers are correct in their own context.

## Reconciliation conclusion

- `raw_prelaunch_review_list_96`: **True**
- `raw_prelaunch_96_equals_clean_not_verified`: **False**
- The CLEAN NOT_VERIFIED count is 95, not 96.
