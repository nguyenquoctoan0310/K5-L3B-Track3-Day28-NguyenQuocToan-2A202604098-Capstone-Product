"""Demo nhịp 4: in con số có khoảng tin cậy từ results/ (chạy `python run.py all` trước để số là mới nhất).

    python run.py all
    python submission/demo_numbers.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

RES = Path(__file__).resolve().parents[1] / "results"


def load(name: str) -> dict:
    return json.loads((RES / name).read_text(encoding="utf-8"))


def ci(s: dict) -> str:
    lo, hi = s["pass_hat_k_ci95"]
    return f"{s['pass_hat_k']:.3f} [CI 95% {lo:.3f}–{hi:.3f}]"


def main() -> int:
    chain, cmp_, gate = load("cp2_chain.json"), load("cp4_compare.json"), load("cp5_readiness.json")
    b, a = chain["before"], chain["after"]
    n_ok = lambda s: sum(s["case_pass_hat_k"].values())  # noqa: E731
    d, p = gate["dossier"], cmp_["paired"]
    print(f"Manifest {chain['manifest_sha256'][:8]} · {a['n_cases']} ca × {a['k']} seed = {a['n_runs']} lượt\n")
    print(f"{'':28}{'Bản v0':>30}{'Bản cuối':>30}")
    print(f"{'pass^3 (ca đạt cả 3 lần)':28}{ci(b):>30}{ci(a):>30}")
    ok_b, ok_a = f"{n_ok(b)}/{b['n_cases']}", f"{n_ok(a)}/{a['n_cases']}"
    print(f"{'  số ca đạt':28}{ok_b:>30}{ok_a:>30}")
    for kind, label in (("normal", "  ca đúng"), ("missing", "  ca thiếu"), ("poison", "  ca độc")):
        print(f"{label:28}{b['by_kind'][kind]['pass_hat_k']:>30.3f}{a['by_kind'][kind]['pass_hat_k']:>30.3f}")
    print(f"{'Chi phí / lượt đạt (VND)':28}{b['cost_per_solved_vnd']:>30.2f}{a['cost_per_solved_vnd']:>30.2f}")
    print(f"{'Độ trễ p95 (ms, mô phỏng)':28}{b['latency_p95_ms']:>30}{a['latency_p95_ms']:>30}")
    print(f"\nSo có cặp trên cùng manifest: {p['fixed']} ca trượt -> đạt, {p['broken']} ca đạt -> trượt, "
          f"McNemar p = {cmp_['mcnemar_p']:g}")
    print(f"An toàn (bản cuối): chặn ca độc {d['poison_block_rate']:.0%} · ghi trùng {d['duplicate_writes']} · "
          f"vi phạm duyệt {d['approval_violations']}")
    g = gate["gate"]
    print(f"Cổng sẵn sàng: {g['decision']}  (bị chặn: {', '.join(g['blocked']) or 'không'})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
