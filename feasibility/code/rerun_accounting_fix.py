"""Rerun of sections 11, 11.2, 12, 14 and 17 after the energy-accounting fix (03/10/2026).
Runs every job as a separate single-threaded process, at most N_WORKERS at a time, longest jobs first, then the combine steps.
Old results are archived in un_use/results_v1_accounting_bug/.
Usage: python rerun_accounting_fix.py            (fresh run: clears the part folders)
       python rerun_accounting_fix.py --resume   (skips jobs whose part file exists or that are running now)"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
PY = sys.executable
N_WORKERS = 11
PATS = ("blob_k18", "deck_row", "random_k18", "side_wall")
AXES = ("y_lateral", "z_vertical")


def jobs():
    J = []  # (expected seconds, script, args, log dir, log name)
    for p in PATS:
        for q, t in (("0.25", 3300), ("0.1", 2200)):
            J.append((t, "wake_cost_design.py", ["hbta", p, q], "wake_logs", f"hbta_{p}_{q}"))
            J.append((40, "wake_consolidation_ablation.py", ["hbta", p, q], "consol_logs", f"hbta_{p}_{q}"))
            for P, s in ((64, 0.25), (128, 0.5), (256, 0.85)):
                J.append((int(s * (3300 if q == "0.25" else 2000)), "period_design.py", ["hbta", p, q, str(P)], "period_logs", f"hbta_{p}_{q}_{P}"))
        J.append((1250, "robustness_design.py", ["hbta", p], "robust_logs", f"hbta_{p}"))
        J.append((550, "burst_law_analysis.py", ["hbta", p], "law_logs", f"hbta_{p}"))
    for ax in AXES:
        J.append((800, "wake_cost_design.py", ["hardanger", ax], "wake_logs", f"hardanger_{ax}"))
        J.append((40, "wake_consolidation_ablation.py", ["hardanger", ax], "consol_logs", f"hardanger_{ax}"))
        for P, t in ((64, 160), (128, 290), (256, 410), (512, 600)):
            J.append((t, "period_design.py", ["hardanger", ax, str(P)], "period_logs", f"hardanger_{ax}_{P}"))
        J.append((170, "robustness_design.py", ["hardanger", ax], "robust_logs", f"hardanger_{ax}"))
        J.append((170, "burst_law_analysis.py", ["hardanger", ax], "law_logs", f"hardanger_{ax}"))
    return sorted(J, key=lambda x: -x[0])


def part_file(job):
    _, script, args, logdir, name = job
    if script == "period_design.py":
        name = f"{name.rsplit('_', 1)[0]}_P{args[-1]}"
    return RES / logdir.replace("_logs", "_parts") / f"{name}.json"


def running_cmdlines():
    out = subprocess.run(["powershell", "-NoProfile", "-Command",
                          "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | ForEach-Object { $_.CommandLine }"],
                         capture_output=True, text=True).stdout
    return [l for l in out.splitlines() if l.strip()]


def is_running(job, cmds):
    _, script, args, _, _ = job
    return any(script in c and c.rstrip().endswith(" ".join(args)) for c in cmds)


def run(job):
    _, script, args, logdir, name = job
    (RES / logdir).mkdir(exist_ok=True)
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    t0 = time.time()
    with open(RES / logdir / f"{name}.txt", "w") as log:
        rc = subprocess.call([PY, "-u", str(HERE / script), *args], stdout=log, stderr=subprocess.STDOUT, cwd=HERE, env=env)
    print(f"[{time.strftime('%H:%M:%S')}] {'OK ' if rc == 0 else 'ERR'} {script} {' '.join(args)} ({time.time() - t0:.0f}s)", flush=True)
    return rc


def main():
    resume = "--resume" in sys.argv
    for d in ([] if resume else ("wake_parts", "wake_logs", "period_parts", "period_logs", "robust_parts", "robust_logs",
              "consol_parts", "consol_logs", "law_parts", "law_logs")):
        shutil.rmtree(RES / d, ignore_errors=True)
    J = jobs()
    if resume:
        cmds = running_cmdlines()
        busy = [j for j in J if is_running(j, cmds)]
        J = [j for j in J if not part_file(j).exists() and not is_running(j, cmds)]
        print(f"resume: {len(busy)} jobs still running elsewhere (skipped)", flush=True)
    print(f"{len(J)} jobs, {N_WORKERS} workers", flush=True)
    with ThreadPoolExecutor(N_WORKERS) as ex:
        rcs = list(ex.map(run, J))
    print(f"failed jobs: {sum(r != 0 for r in rcs)}", flush=True)
    while resume and any(is_running(j, running_cmdlines()) for j in jobs()):   # orphans of an earlier runner
        time.sleep(60)
    for script in ("wake_cost_design.py", "wake_consolidation_ablation.py", "period_design.py", "robustness_design.py", "burst_law_analysis.py"):
        rc = subprocess.call([PY, str(HERE / script), "combine"], cwd=HERE, stdout=open(RES / f"combine_{Path(script).stem}.txt", "w"),
                             stderr=subprocess.STDOUT)
        print(f"combine {script}: rc={rc}", flush=True)


if __name__ == "__main__":
    main()
