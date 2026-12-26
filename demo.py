"""Demo: a blind intercept-resend eavesdropper vs. sentinel and key error rates.

Uses the corrected polarization model in bb84_core.py. Run: python demo.py
"""

from __future__ import annotations

import argparse
import math
import random

import numpy as np

from bb84_core import BB84SentinelProtocol, EveAttacker

QBER_LIMIT = 0.11
DELTA_THRESHOLD = 0.02


def run_session(n_bits: int, p_intercept: float | None, seed: int) -> dict[str, float]:
    rng = random.Random(seed)
    protocol = BB84SentinelProtocol(n_bits=n_bits, rng=rng)
    eve = EveAttacker(p_intercept, rng=rng) if p_intercept is not None else None
    key_err, sent_err = protocol.simulate_session(eve)
    # A tiny run can sift no bits at all, so a rate may not exist.
    total = float(np.mean(key_err + sent_err)) if key_err or sent_err else float("nan")
    s = float(np.mean(sent_err)) if sent_err else float("nan")
    k = float(np.mean(key_err)) if key_err else float("nan")
    return {"sentinel": s, "key": k, "total": total, "delta": k - s}


def _rate(value: float, spec: str = ".2%") -> str:
    return "n/a (no sifted bits)" if math.isnan(value) else format(value, spec)


def _flag(value: float, limit: float) -> str:
    if math.isnan(value):
        return "undecided"
    return "yes" if value > limit else "no"


def report(title: str, r: dict[str, float]) -> None:
    print(title)
    print(f"  sentinel error rate : {_rate(r['sentinel'])}")
    print(f"  key error rate      : {_rate(r['key'])}")
    print(f"  overall QBER        : {_rate(r['total'])}  (abort above {QBER_LIMIT:.0%})")
    print(f"  delta (key - sent.) : {_rate(r['delta'], '+.2%')}")
    print(f"  delta flag          : {_flag(abs(r['delta']), DELTA_THRESHOLD)}")
    print(f"  QBER abort          : {_flag(r['total'], QBER_LIMIT)}\n")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--n-bits", type=int, default=4000)
    ap.add_argument("--p-intercept", type=float, default=0.5)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    if args.n_bits < 1:
        ap.error("--n-bits must be at least 1")
    if not 0.0 <= args.p_intercept <= 1.0:
        ap.error("--p-intercept must be between 0 and 1")

    report("No eavesdropper (channel noise only)", run_session(args.n_bits, None, args.seed))
    report(
        f"Blind eavesdropper intercepting {args.p_intercept:.0%} of qubits",
        run_session(args.n_bits, args.p_intercept, args.seed),
    )
    print("A blind Eve cannot tell sentinels from key qubits, so both error rates rise")
    print("together. The delta carries no information beyond the overall QBER.")


if __name__ == "__main__":
    main()
