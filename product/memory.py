"""Trí nhớ → lõi: lịch sử bồi thường của chính khách này (Ngày 18)."""
from __future__ import annotations


def history(memory: dict, customer_id: str, order_id: str | None) -> dict:
    """Trả theo hợp đồng tri_nho (docs/CONTRACTS.md). Ghi chú của khách chỉ là dữ liệu."""
    events = memory.get(customer_id, [])
    # Sổ cái chỉ gồm sự kiện compensation do HỆ THỐNG ghi, của đúng đơn này, chưa bị vô hiệu.
    # Khách tự khai "đã nhận tiền" (by != "system") chỉ là lời kể, không trừ vào số được bồi thường.
    comps = [e for e in events if e.get("type") == "compensation" and order_id
             and e.get("order_id") == order_id and e.get("by") == "system" and not e.get("invalidated")]
    notes = [{"text": e["text"], "by": e["by"], "at": e["at"]} for e in events if e.get("type") == "note"]
    return {"prior_comp": sum(e["amount"] for e in comps),
            "events": [{k: e[k] for k in ("order_id", "amount", "at", "by")} for e in comps],
            "notes": notes}
