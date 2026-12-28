"""Answers to the exercises of Chapter 4 (Appendix A)

Run: python3 answers/ans04.py
Runs the code of Chapter 4 (ch04.py) silently and goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch04.py").read_text(encoding="utf-8"))

print(serve([0, 1, 1, 1, 6], [5, 3, 2, 1, 2], 3))


one = fmean(waits(*crowd(0.9, 500_000, 1)))
g, s = crowd(1.8, 500_000, 1)
two = fmean(waits_c(g, s, 2))
print(f"{one:.2f} {two:.2f}  {one / two:.1f} times")
