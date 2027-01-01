#!/usr/bin/env python3
"""Restore the final compressed research implementation into this directory."""
from pathlib import Path
import lzma

root = Path(__file__).resolve().parents[1]
source = Path(__file__).with_name("backtest_choch_ote_sr_final.py.xz")
target = Path(__file__).with_name("backtest_choch_ote_sr.py")
target.write_bytes(lzma.decompress(source.read_bytes()))
print(f"Restored {target}")
