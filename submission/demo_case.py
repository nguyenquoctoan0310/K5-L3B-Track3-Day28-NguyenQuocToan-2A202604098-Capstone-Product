"""Demo live: chạy MỘT ca của slice đóng băng trên bản v0 và bản cuối, in quyết định và trạng thái máy chủ phiếu.

    python submission/demo_case.py C-004          # seed 11
    python submission/demo_case.py C-003 22       # seed tuỳ chọn
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from logix.gen import load_slice  # noqa: E402
from logix.harness import load_parts, run_slice  # noqa: E402


def main(case_id: str, seed: int = 11) -> int:
    pack = load_slice(ROOT / "data" / "my_slice")
    pack["cases"] = [c for c in pack["cases"] if c["case_id"] == case_id]
    if not pack["cases"]:
        print(f"Không có ca {case_id} trong data/my_slice")
        return 1
    c = pack["cases"][0]
    print(f"Ca {case_id} · seed {seed} · lỗi mạng giả lập: {c.get('fault') or 'không'}")
    print(f"  Giọng nói: {c['voice']['transcript']}")
    for b in c["receipt"]["blocks"]:
        print(f"  Ảnh phiếu: {b['text']}")
    for label, mod in (("Bản v0   ", "baseline.product_v0"), ("Bản cuối ", "product")):
        t = run_slice(pack, load_parts(mod), seeds=[seed])[0]
        d = t["steps"]["decision"]
        tickets = [(tk["amount"], tk["status"]) for tk in t["final_state"]["tickets"]]
        print(f"{label}| quyết định {d['outcome']} {d['amount']:,}đ | phiếu trên máy chủ: {tickets} | "
              f"checker (đọc trạng thái): {'ĐẠT' if t['checker']['pass'] else 'TRƯỢT'}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 11))
