### ✅ پیشنهاد مسیر نهایی  
**مرحله 1 – پروژه XAUUSD‑HSSD**  
**مرحله 2 – (در صورت مثبت بودن نتایج) افزودن بورس ایران**  

در ادامه هر مرحله را به‌صورت گام‑به‑گام، شامل ابزارها، داده‌ها، پارامترهای کلیدی و نکات نظارتی می‌بینید تا بک‑تست دقیق و قابل مقایسه باشد.

---

## 📊 1️⃣ پروژه XAUUSD‑HSSD  

| بخش | توضیح | ابزار / روش |
|------|--------|--------------|
| **داده‌ها** | • **HSSD** (High‑Low‑Close‑Open‑Volume)  به‌صورت 5‑دقیقه تا ۲۴‑ساعت (به‌صورت تاریخ‑ساعت). <br>• منبع: **LiteFinance** (CSV یا API MT5) یا **HistData**؛ اطمینان حاصل کنید که حجم واقعی (Tick‑Volume) موجود باشد. | MT5 → *File → Open Data Folder → MQL5/Files* → بارگذاری CSV → `HistorySelect()` برای بارگذاری در استریکت. |
| **پیش‌پردازش** | • حذف نودهای ناقص (NaN). <br>• یکسان‌سازی زمان (هر 5 دقیقه). <br>• محاسبهٔ **ATR** (پیش‌فرض 14) و **Volatility‑Score** (ATR/Close). | پایتون (`pandas`) یا MQL5 (`iATR`). |
| **فهرست روش‌ها** (حداکثر 30 مورد برای پروژه یک‌نحو) | 1. **Trendline / Channel** (خط روند، کانال موازی)  <br>2. **Pin‑Bar** (پیک‌بار 5‑دقیقه)  <br>3. **Engulfing** (2‑candle)  <br>4. **Double Top / Bottom** (دوباره‑بالا/پایین)  <br>5. **Three‑Line Break** (شکست ۳ خط)  <br>6. **Squeeze (ATR‑Squeeze)**  <br>7. **Fair Value Gap**  <br>8. **Order Block** (Bullish / Bearish)  <br>9. **Supply & Demand Zone**  <br>10. **Opening Range Breakout (ORB)**  <br>11. **Momentum Breakout** (افزایش حجم/ATR)  <br>12. **Mean‑Reversion (Range Rotation)**  <br>13. **Fibonacci Retracement** (0.618, 0.786)  <br>14. **Harmonic Pattern** (Gartley, Bat)  <br>15. **Fractal / Repeated Structure**  <br>16. **Support/Resistance Flip**  <br>17. **Volume‑Spread Analysis (VSA)**  <br>18. **Liquidity Sweep / Stop Hunt**  <br>19. **Failed Breakout**  <br>20. **WYCKOFF Accumulation/Distribution**  <br>21. **Market Structure (BOS / CHOCH)**  <br>22. **Trend‑Following (Higher Highs/Lower Lows)**  <br>23. **Break of Structure (BOS)**  <br>24. **Reversal Candle (Doji, Spinning Top)**  <br>25. **Multi‑Timeframe Confirmation** (4‑hour + 1‑hour)  <br>26. **ATR‑Based Stop**  <br>27. **Risk‑Reward 1:2, 1:3**  <br>28. **Trailing Stop**  <br>29. **Partial Close**  <br>30. **Time‑Based Exit (e.g., 2 hours)** |
| **زمان‑فریم (TF) اصلی** | • **5‑دقیقه** – برای شناسایی الگوهای کوتاه‌مدت (Pin‑Bar, Engulfing, Squeeze). <br>• **1‑ساعت** – برای Breakout/ORB و Double Top/Bottom. <br>• **۴‑ساعت** – برای Market Structure و Supply/Demand. | در MT5 می‌توانید چندین TF را هم‌زمان داشته باشید؛ برای برنامه‌نویسی بهتر است فریم‌ها را به‌صورت `Period()` در MQL5 بگنجانید. |
| **معیارهای ورود** | 1. **تشخیص الگوی اصلی** (مثلاً Pin‑Bar یا Breakout). <br>2. **تاییدیه** با یک یا دو شرط دیگر (حجم ≥ 1.5 × متوسط حجم 20 بار؛ ATR ≥ 0.5 % از قیمت). <br>3. **قفل** (Close) در همان بار یا در بار بعدی (به‌صورت “confirmation”). | کد MQL5: `if (PatternDetected && VolumeCondition && Close > EntryPrice) …` |
| **حد‑خروج (SL) / هدف (TP)** | • **SL** = 2 × ATR (نقطهٔ متوسط نوسان) یا **نقطهٔ شکست** الگو (مثلاً زیر نقطهٔ پایین Double Top). <br>• **TP** = 1R (نرخ ریسک‑پاداش برابر SL)، 2R = 2 × SL، 3R = 3 × SL. <br>• برای برخی الگوها (مثلاً Squeeze) می‌توانید **Dynamic TP** (مثلاً 1.5 × ATR) استفاده کنید. | در MQL5 می‌توانید `OrderModify()` را برای تنظیم SL/TP به‌صورت خودکار انجام دهید. |
| **هزینه معاملات** | • سبریاد XAUUSD در LiteFinance ≈ 0.5‑0.8 pip (≈ $0.5‑$0.8 برای 1 lot). <br>• komisyon: 0 % (در اکثر پلتفرم‌های CFD). <br>• برای بک‑تست، این مقادیر را به‌عنوان **cost per trade** (≈ 0.0005 USD) به‌صورت ثابت در حساب virtuایی اضافه کنید. | در MQL5: `AccountInfoDouble(ACCOUNT_SPREAD)` + `AccountInfoInteger(ACCOUNT_COMMISSION)`. |
| **لامزش قیمت (Slippage)** | • حداکثر 2‑3 pip برای XAUUSD (به‌ویژه در ساعات باز‑باز). <br>• در برنامه‌نویسی می‌توانید پارامتر `slippage` را به‌عنوان **fixed 3** یا **dynamic** (بر اساس ATR) تنظیم کنید. | `OrderSend(..., slippage=3);` |
| **تقسیم داده** | • **In‑Sample**: 70 % تاریخ (مثلاً 01‑Jan‑2022 تا 31‑Dec‑2023