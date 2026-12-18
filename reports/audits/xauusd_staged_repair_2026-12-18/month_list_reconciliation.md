# XAUUSD month list reconciliation

## Two lists, two meanings

- **Review list**: 96 months, 2003-05 to 2011-04. Source: `scripts/xauusd_not_verified_95_review.py`.
- **Dataset classification**: 95 months, 2003-05 to 2011-03. This is the NOT_VERIFIED count in the CLEAN dataset.

## Why they differ

The review list includes **2011-04**. In the CLEAN dataset, 2011-04 is INCOMPLETE, not NOT_VERIFIED.

## Checks

- `raw_prelaunch_review_list_96`: **True**
- `raw_prelaunch_96_equals_clean_not_verified`: **False**

## Conclusion

The CLEAN NOT_VERIFIED count is 95. The 96-month review list is the broader pre-launch review set.
