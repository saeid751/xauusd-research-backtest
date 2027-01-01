# کد نهایی آزمایش CHoCH + OTE + H1/H4

نسخهٔ نهایی اجراشده در این آزمایش در فایل فشردهٔ زیر نگهداری می‌شود:

- backtest_choch_ote_sr_final.py.xz

برای بازیابی کد پایتون در محیطی که Python 3 دارد:

```bash
python scripts/restore_final_script.py
python -m py_compile scripts/backtest_choch_ote_sr.py
python -m unittest discover -s tests -v
```

این نسخه شامل این اصلاحات است: تشخیص causal پیوت 3/3، فیلتر جهت‌دار مقاومت/حمایت، الزام هم‌پوشانی ناحیهٔ ورود با باند S/R در H1/H4، ورود بعد از تأیید M1، کنترل گپ، SL ساختاری، TPهای 1R/2R/3R، و CI خوشه‌ای بر مبنای رویداد CHoCH.
