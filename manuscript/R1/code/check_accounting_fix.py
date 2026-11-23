"""Check of the energy-accounting fix (03/10/2026): a whole-period node costs 0 wake-ups; the c-aware designs stay within
budget; the slow (wake_cost_design.greedy_energy, burst mode) and fast (period_design.greedy_period, P = 64) greedy
designs coincide.  Hardanger vertical, Storm Nina outage, q = 0.25."""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from burst_design import MAIN, Model, WIN, joint_cov, wakeups  # noqa: E402
from period_design import greedy_period, runs_of  # noqa: E402
from wake_cost_design import energy_of, greedy_energy  # noqa: E402


def main():
    from fir_index import lagged_cov
    c_ = dict(np.load(MAIN / "cache" / "hardanger_timeseries_2hz.npz", allow_pickle=True))
    Y, present, src = c_["Y"], c_["present"], c_["source"]
    Y = np.nan_to_num(Y - np.nanmean(Y, axis=3, keepdims=True)); full = present.all(axis=1); n = Y.shape[1]
    tr = np.flatnonzero(~np.isin(src, ["StormOle", "StormUrd", "StormNina"]) & full)
    J = joint_cov(lagged_cov([Y[r, :, 1] for r in tr], WIN // 2), n)
    O = np.array([0, 1, 3, 4, 14, 15, 18, 19]); A = np.array([i for i in range(n) if i not in O])
    model = Model(J, O, 1e-6); model.O = O
    assert runs_of(np.ones(WIN, bool)) == 0 and wakeups(np.ones((2, WIN), bool)) == 0
    m = 16
    for c in (2, 8, 32):
        E = len(A) * (m + c); t0 = time.time()
        fast = greedy_period(model, n, A, c, E, WIN); t1 = time.time()
        slow, e_slow = greedy_energy(model, n, A, c, E, True); t2 = time.time()
        lens = sorted(int(x) for x in fast[A].sum(axis=1))
        print(f"c={c}: budget {E}; fast energy {energy_of(fast, A, c):.0f} (r_cs {model.rcs(fast):.4f}, {t1 - t0:.0f}s), "
              f"slow energy {energy_of(slow, A, c):.0f} (r_cs {model.rcs(slow):.4f}, {t2 - t1:.0f}s); same mask: {bool((fast == slow).all())}; "
              f"lengths {lens}; wake-ups {sum(runs_of(fast[a]) for a in A)}")
        assert energy_of(fast, A, c) <= E + 1e-9 and energy_of(slow, A, c) <= E + 1e-9


if __name__ == "__main__":
    main()
