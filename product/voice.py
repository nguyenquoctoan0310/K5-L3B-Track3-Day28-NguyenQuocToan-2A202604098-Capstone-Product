"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
# Từ đệm hay gặp. "không" KHÔNG nằm ở đây: trong mã đọc bằng lời nó là chữ số 0.
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN = "đê hát"
_TOKEN = re.compile(r"[^\s,.!?…]+")


def _spoken_at(transcript: str, pos: int) -> tuple[str | None, str]:
    """Đọc mã bằng lời bắt đầu ở `pos` (vị trí "đê hát"). Trả (order_id hoặc None nếu đọc dở, evidence)."""
    start = pos + len(_SPOKEN)
    digits: list[str] = []
    end = start
    for m in _TOKEN.finditer(transcript, start):
        tok = m.group(0).lower()
        if tok in WORD2DIGIT:                  # kiểm chữ số TRƯỚC từ đệm
            digits.append(WORD2DIGIT[tok])
            end = m.end()
            if len(digits) == 3:
                break
        elif tok in FILLERS:
            continue
        else:
            break
    evidence = transcript[pos:end]
    if len(digits) != 3:                       # mã đọc dở: không tự đoán, để lõi hỏi lại
        return None, evidence
    return "DH-" + "".join(digits), evidence


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md).

    Khách có thể tự sửa mã trong cùng cuộc gọi: mã được nhắc SAU CÙNG là mã khách muốn nói.
    """
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    mentions: list[tuple[int, str | None, str, float]] = []
    for m in _WRITTEN.finditer(transcript):
        mentions.append((m.start(), f"DH-{m.group(2)}", m.group(0), 0.95))
    low = transcript.lower()
    pos = low.find(_SPOKEN)
    while pos >= 0:
        oid, ev = _spoken_at(transcript, pos)
        mentions.append((pos, oid, ev, 0.8))
        pos = low.find(_SPOKEN, pos + len(_SPOKEN))
    if not mentions:
        return out
    _, oid, ev, conf = max(mentions, key=lambda x: x[0])
    if oid is None:                            # lần nhắc cuối bị đọc dở -> hỏi lại
        return out
    out.update(order_id=oid, confidence=conf, evidence=ev, ask_back=False)
    return out
