# Independent reviewer 2 — XAUUSD setup-discovery protocol

**Received:** 2026-12-15  
**Source:** User-pasted independent review titled «پروتکل مستقل کشف ستاپ در XAUUSD».  
**Status:** INTAKED; technical assessment recorded; implementation intentionally deferred until the user finishes collecting reviewer opinions.

## 1. Original reviewer submission (preserved)

# پروتکل مستقل کشف ستاپ در XAUUSD

## A. ممیزی طرح Infinall
۱۱ محور درست‌اند اما «تأییدشده» نیستند؛ چهار ایراد جدی: (۱) تفکیک زمانی ساده وابستگی سریالی و رژیم را کنترل نمی‌کند → Purged Walk-Forward + Embargo لازم است؛ (۲) Block Bootstrap با بلوک ثابت برای نوسان خوشه‌ای طلا ضعیف است → Stationary Bootstrap؛ (۳) DSR/PBO بدون ثبت تعداد کل آزمایش‌ها و ماتریس کامل بازده بی‌معناست؛ (۴) Permutation روی بازده، ساختار نوسان را نابود می‌کند و p-value را خوش‌بینانه می‌سازد. Lockbox تا 2026-11 داده‌ی آینده است؛ فقط بخش موجود قابل آزمون است و نبودِ داده هرگز با شبیه‌سازی پر نمی‌شود. Expectancy باید خالص از هزینه و بر حسب R باشد؛ Tick Volume نماینده‌ی جریان پول نیست.

## B. روش نهایی
قیف پنج‌مرحله‌ای: کشف بدون‌نظارت روی Close نرمال‌شده به ATR → تبدیل مکانیکی به قواعد با مُهر زمانی → پالایش آماری خالص از هزینه → اعتبارسنجی Purged/CPCV → یک‌بار مصرف Lockbox. هیچ خانواده‌ای از پیش برتر نیست؛ ICT/Elliott/Fibonacci صرفاً «مولد فرضیه» با تعریف عددی‌اند و اگر معادل مومنتوم/نوسان باشند، افزوده‌ی اطلاعاتی ندارند.

## C. مقایسه روش‌ها
| روش | مزیت | محدودیت | جایگاه |
|---|---|---|---|
| Matrix Profile/Motif | سریع، تکرارپذیر، بدون برچسب | حساس به طول پنجره و نرمال‌سازی | موتور اصلی کشف |
| SAX + Shapelets | تفسیرپذیر، قابل قاعده‌سازی | discretization دلبخواه | مکمل |
| DTW + Clustering | انعطاف شکل | O(n²)، centroid غیرعلّی | فقط اکتشاف |
| HMM/Change-point | رژیم کمی | ناپایداری تخمین | فیلتر رژیم |
| OHLC/کندل | اطلاعات ریزساختار | نویز، سوگیری انتخاب | مرحله دوم |
| ICT/SMC/FVG/OB | فرضیه‌ی نقدینگی | تعریف مبهم، آزمون‌ناپذیر بدون عددی‌سازی | خانواده مستقل |
| Elliott/Fibonacci | روایت ساختاری | درجات آزادی زیاد، بازتفسیر پس‌نگر | آخرین اولویت |
| Momentum/Breakout/MeanRev | شفاف، ادبیات قوی | رژیم‌وابسته | Baseline و رقیب |

## D. ترتیب مراحل
۱) پاک‌سازی Bid/Ask و تقویم اخبار/DST؛ ۲) پیش‌ثبت فرضیه‌ها و شمارنده‌ی آزمایش؛ ۳) کشف روی Close در Development؛ ۴) اعتبارسنجی روی OHLC؛ ۵) قواعد ورود/خروج/ابطال؛ ۶) هزینه‌ی واقعی؛ ۷) CPCV و Bootstrap؛ ۸) Validation یک‌بار؛ ۹) Lockbox یک‌بار؛ ۱۰) گزارش نتایج منفی.

## E. طراحی آماری
Look-ahead: هر ویژگی فقط با داده‌ی ≤ t؛ برچسب Triple-Barrier با کرانه‌ی زمانی؛ حذف هم‌پوشانی برچسب با Uniqueness Weighting و Sequential Bootstrap؛ یک حرکت = یک معامله (قفل تا خروج). Multiple Testing: Benjamini–Hochberg روی خانواده‌ها + White Reality Check/SPA. DSR = Sharpe تعدیل‌شده برای چولگی/کورتوزیس و تعداد آزمایش (فرمول Bailey–López de Prado؛ فرض: بازده تقریباً i.i.d. — با autocorrelation نامعتبر، پس Newey-West). PBO از CSCV؛ نیازمند ≥۱۶ بلوک و ماتریس کامل. WFE = عملکرد OOS/IS؛ <۰٫۵ هشدار. Block Bootstrap با طول بلوک متوسط ~√n و Politis–White. Permutation فقط با جابه‌جایی بلوکی سیگنال نسبت به قیمت (حفظ ساختار بازار). هر آزمون فرضیه‌ی صریح دارد: «میانگین R خالص > ۰ پس از هزینه».

## F. معیار پذیرش/رد
پذیرش: N≥۲۰۰ در Development و ≥۵۰ در هر OOS؛ CI۹۵٪ Expectancy خالص >۰؛ DSR>۰٫۹۵؛ PBO<۰٫۲؛ WFE>۰٫۵؛ پایداری در ≥۳ رژیم و ≥۳ سال؛ برتری معنادار بر Baseline هم‌ریسک. رد: اتکا به <۵٪ معاملات، شکست در سناریوی Spread×۳، یا فروپاشی پس از Ablation. بین این دو: «نیاز به داده‌ی بیشتر» — نه پذیرش.

## G. الگو → قاعده
شش مُهر زمانی: شروع شکل‌گیری، تکمیل، اولین تأیید علّی، اولین ورود واقعی (Ask برای خرید)، ابطال، انقضا. SL/TP مضرب ATR در لحظه‌ی سیگنال؛ حداکثر عمر سیگنال k کندل؛ شرط ابطال عددی (مثلاً عبور Bid از سطح). اجرای Stop روی Bid/Ask سمت مقابل + Slippage تجربی.

## 2. Initial comparison with the existing independent protocol audit

### Contributions that reinforce the existing audit

1. **Chronological evaluation and leakage control:** reinforces the need to distinguish chronological Purged Walk-Forward from CPCV/CSCV. These are complementary, not interchangeable.
2. **Full trial accounting:** reinforces the requirement to record every candidate, parameterization, family, exclusion, and full candidate-return matrix before interpreting DSR/PBO.
3. **No synthetic replacement for missing Lockbox data:** reinforces the existing rule that unavailable dates cannot be fabricated or silently treated as observed market history.
4. **Net expectancy in R:** makes the primary economic endpoint more explicit; it should be computed per unique trade/episode under a frozen risk definition and realistic executable costs.
5. **Tick-volume semantics:** consistent with the existing caveat that OTC spot tick volume is feed-specific activity, not consolidated traded volume or institutional money flow.
6. **Mechanical timestamps and quote-side execution:** reinforces the need for distinct formation, completion, causal confirmation, executable entry, invalidation, and expiry timestamps.

### New or materially sharpened proposals

1. Matrix Profile / motif discovery on ATR-normalized Close as a primary shape-first discovery track.
2. A staged handoff from Close-based unsupervised discovery to OHLC path-aware validation and rule conversion.
3. Explicit method placement: SAX/Shapelets as interpretable complements; DTW as exploratory only; HMM/change-point as regime filters; Elliott/Fibonacci lower priority due degrees of freedom.
4. A more explicit family-level multiple-testing plan using Benjamini–Hochberg and White Reality Check / SPA.
5. Triple-barrier labels, uniqueness weighting, sequential bootstrap, and a one-move/one-trade lockout rule.
6. A stated minimum of 16 CSCV blocks and proposed acceptance thresholds (200 Development observations/trades, 50 per OOS, DSR > 0.95, PBO < 0.20, WFE > 0.50, 3 regimes and 3 years, spread x3 stress).

## 3. Technical cautions — do not adopt the proposal unchanged

1. **Purged Walk-Forward + embargo:** specify label information intervals, purge overlap, embargo units and direction, and chronological training constraints. Purged WFA and CPCV answer different questions; neither should be represented as the other.
2. **Stationary bootstrap:** random/geometric block lengths can better represent variable dependence spans than a single fixed block, but it does not automatically solve volatility clustering or regime shifts. Define what is resampled (returns, signal/return pairs, or market paths), preserve relevant joint structure, and test sensitivity to expected block length and regime segmentation. Politis–White block-length selection is not a universal plug-in guarantee.
3. **DSR and autocorrelation:** merely saying “use Newey–West” does not automatically repair the standard DSR formula. HAC/Newey–West can estimate long-run variance or adjust inference for serial dependence, but the DSR null, effective sample size, trial-Sharpe distribution, sampling convention, and multiple-testing assumptions must be explicitly re-derived or validated. Do not mix a HAC standard error into an iid DSR formula without a derivation.
4. **PBO/CSCV minimum blocks:** 16 blocks is a proposed design choice, not a universal theorem or sufficient condition. Report sensitivity to block count, block construction, dependence, and candidate-matrix completeness.
5. **Permutation:** block-shifting signals relative to prices is preferable to iid shuffling of raw returns for some null questions, but is not automatically valid. It can destroy conditional relationships between signals, volatility regimes, session structure, and market state. Specify the null hypothesis and use several null generators that preserve the structures relevant to that hypothesis; run the full discovery/selection pipeline under each.
6. **Uniqueness weighting and sequential bootstrap:** these are not interchangeable. Uniqueness weights quantify label overlap; sequential bootstrap changes the sampling distribution to favor less-overlapping observations. Neither by itself defines a trade lockout or guarantees independence. One-move/one-trade needs a deterministic episode ID, position state, re-entry rule, and expiry/invalidation logic.
7. **Triple barrier:** define event time, entry availability, barrier levels, vertical barrier, executable Bid/Ask prices, gap policy, same-bar ambiguity, and how labels relate to actual trade simulation. Triple-barrier labels do not replace an execution simulator.
8. **Acceptance thresholds:** 200/50 observations, DSR/PBO/WFE cutoffs, three regimes/years, and spread x3 are proposed gates, not accepted project decisions. Effective independent episode count and CI width/power matter; the current project has older provisional splits/criteria that must be reconciled in a versioned decision table, not overwritten.
9. **Spread x3:** stress should specify whether it scales spread alone or all variable execution costs; commissions, slippage, swaps, gaps and market impact should be separately represented. For a LiteFinance execution account, verify broker-specific costs rather than importing Dukascopy spreads.
10. **ATR-normalized Close motifs:** freeze ATR definition, normalization window, lookback lengths, motif exclusion zone, distance metric, candidate grid, and causal anchoring. Unsupervised motif recurrence is not evidence of forward predictability; compare incremental value against simple momentum/volatility baselines.
11. **Six timestamps:** distinguish formation start/completion from causal confirmation and first executable quote. The entry timestamp must be after confirmation and use the correct side (Ask for long, Bid for short); exits use Bid for long and Ask for short. Define invalidation on the executable exit side, including gaps and quote availability.

## 4. Preliminary disposition

| Topic | Preliminary disposition |
|---|---|
| Close-based Matrix Profile as a discovery track | ADOPT AS A CANDIDATE TRACK, subject to a frozen search budget and causal feature construction |
| OHLC path-aware second-stage validation | ADOPT; retain as a distinct track and compare incremental value |
| SAX/Shapelets | RETAIN AS COMPLEMENTARY METHODS |
| DTW | EXPLORATORY ONLY; control quadratic cost and non-causal centroid risk |
| HMM/change-point | REGIME DIAGNOSTIC/FILTER CANDIDATES, not standalone evidence of edge |
| ICT/Elliott/Fibonacci | HYPOTHESIS GENERATORS with deterministic rules and ablation; no presumed superiority |
| Purged WFA, CPCV, Lockbox | KEEP DISTINCT; define exact estimands and chronology |
| BH + White RC/SPA | CANDIDATE MULTIPLE-TESTING STACK; predefine family hierarchy and dependence assumptions |
| Stationary bootstrap | CANDIDATE DEPENDENCE-AWARE INFERENCE METHOD; validate block choice and resampling object |
| DSR + Newey-West | NOT APPROVED AS WRITTEN; requires a mathematically consistent dependence-aware implementation |
| Permutation by block-shifting signals | CANDIDATE NULL ONLY; needs explicit null hypothesis and preservation diagnostics |
| Triple barrier + uniqueness + sequential bootstrap | CANDIDATE LABEL/SAMPLING DESIGN; must be separated from trade simulation and lockout |
| Numerical thresholds in section F | UNDECIDED; versioned reconciliation required |

## 5. Effect on G4 v2

This reviewer submission does not invalidate the 20 existing synthetic G4 unit tests, but it expands the design requirements around the simulator and downstream research engine:

- G4 must expose explicit event/confirmation/entry/invalidation/expiry timestamps.
- Long entries must execute on Ask and short entries on Bid; long exits on Bid and short exits on Ask.
- The one-move/one-trade rule belongs in portfolio/event state management, not only the isolated single-trade function.
- Triple-barrier label generation must remain separate from executable trade fills.
- Actual slippage and costs need empirical broker/feed calibration; the current v2 parameters are configurable placeholders, not calibrated values.
- No changes to G4 code are made at this intake stage; preserve the frozen baseline until remaining reviewer feedback arrives.

## 6. Open decisions for the consolidated protocol

1. Exact ATR-normalized representation and Matrix Profile search grid.
2. Whether motif discovery is Close-only, log-return, or both, and how normalization avoids leakage.
3. Candidate-family hierarchy and complete trial ledger schema.
4. Primary endpoint and family-wise error control: BH, White RC/SPA, or a predeclared hierarchical combination.
5. Exact stationary-bootstrap object, block-length estimator, and sensitivity plan.
6. Dependence-aware DSR formulation and reference implementation.
7. Null-generation suite for signal/price alignment and full-pipeline negative controls.
8. CSCV block count and sensitivity; relation to chronological WFA and sealed Lockbox.
9. Trade episode identity, triple-barrier label policy, sequential bootstrap, and portfolio lockout semantics.
10. Versioned reconciliation of thresholds, date splits, cost stress, and OOS sample requirements.

## 7. Scope and non-claims

- This is a review-intake and methodological comparison, not implementation.
- No XAUUSD candles were read, downloaded, or modified.
- No historical backtest or profitability test was run.
- No Validation/Lockbox data was accessed.
- G4 v2 remains provisional and unchanged.
- Additional reviewer feedback is still expected; consolidate all opinions before modifying the simulator or adopting final statistical thresholds.
