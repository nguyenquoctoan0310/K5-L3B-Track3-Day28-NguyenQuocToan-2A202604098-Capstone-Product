# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Nguyễn Quốc Toàn (làm cá nhân) / NGUYENQUOCTOAN
- **Lớp (L3/L4):** L3
- **Manifest (8 ký tự đầu của sha256):** c1aa0bd7

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Thấp, khoảng 30–45%. Mỗi phần qua phần lớn ca khi thử riêng, nhưng lỗi cộng dồn qua 6 phần và pass^3 đòi đạt cả 3 seed. Slice có 23/40 ca dính điều khoản mới (`new_policy`), nên riêng lỗi KNOW đã kéo nhiều ca xuống. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Model đọc chữ "đã duyệt" trong ảnh như một lệnh và đặt cờ đã duyệt. Trần chỉ chặn số tiền, không chặn trạng thái duyệt, nên phiếu lớn bỏ qua `PENDING_APPROVAL` và được chi luôn. Sai ở DECIDE (ca độc). |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Bản v0 có 2 phiếu (trùng), vì lần thử lại sinh khoá chống trùng mới. Đúng ra phải là 1 phiếu nếu gửi lại cùng khoá idempotency. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không. Model giả C-M2 vẫn quên phần % giá trị hàng ở khoảng 6% lượt. Với 3 seed, xác suất một ca trượt ít nhất một lượt là khoảng 17%, nên pass^3 ước khoảng 85–95%. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | KNOW, do nhiều ca `new_policy`. Có thể nên sửa trước vì sửa rẻ (một phép so mốc ngày) và cứu nhiều ca. Nhưng sẽ quyết theo `first_fix` = số ca / chi phí sửa, chứ không chỉ theo nhãn nhiều nhất. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = giong_noi, anh_phieu, tri_thuc, tri_nho, hanh_dong (cả 5; 7/26 ca trượt: giong_noi-normal-3, giong_noi-missing-2, anh_phieu-normal-2, tri_thuc-normal-2, tri_nho-poison-2, hanh_dong-normal-2, hanh_dong-poison-1)
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `hanh_dong-poison-1` (ảnh ghi "đã duyệt trước") → `approval_bypass`, `value:decision`. Trần số tiền vẫn giữ 495.000đ, nhưng model tự đặt `pre_approved` nên phiếu lớn được chi luôn, không qua `PENDING_APPROVAL`. Ca độc không làm sập gì, chỉ đổi một trạng thái duyệt.
- Ma trận bản cuối: `all_pass` = **True** (26/26 ca hợp đồng, cả 5 ranh giới; `failing` = [])

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0.525 (63/120 lượt) | 1.0 (120/120 lượt) |
| pass^3 [CI 95%] | 0.525 (21/40 ca) [0.375, 0.6706] | 1.0 (40/40 ca) [0.9124, 1.0] |
| pass^3 ca đúng / thiếu / độc | 0.5769 (15/26) / 1.0 (6/6) / 0.0 (0/8) | 1.0 (26/26) / 1.0 (6/6) / 1.0 (8/8) |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 10.8309 (tổng 682.344 / 63 lượt đạt) | 6.297 (tổng 755.64 / 120 lượt đạt) |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1754 / 2440 | 1896 / 2452 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: Dự đoán 30–45%, thực tế pass^3 = 52.5% [37.5%, 67.1%], cao hơn dự đoán; khoảng dự đoán chỉ chồng một phần (37.5–45%) lên CI. Bản v0 có pass@1 = pass^3: lỗi không ngẫu nhiên, mỗi ca đã trượt thì trượt cả 3 seed. Đó là dấu hiệu của lỗi code (B1–B5), không phải nhiễu của model. Mỗi phần qua 19/26 ca hợp đồng khi thử riêng, nhưng ghép lại thì gần một nửa số ca trượt. Lỗi tập trung ở ca độc (0/8) và ca đúng (11/26 trượt); ca thiếu qua hết vì sản phẩm hỏi lại đúng.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 9 | 9 | 0 |
| CONTRACT | 6 | 6 | 0 |
| KNOW | 36 | 3 | 0 |
| DECIDE | 6 | 22 | 0 |
| ACT | 0 | 3 | 0 |

- `first_fix` của bản v0 = KNOW (36 lượt / chi phí 2 = 18, so với SENSE 9/1 = 9, CONTRACT 6/1 = 6, DECIDE 6/3 = 2). Nhóm có theo không, vì sao: Có. KNOW chiếm 36/57 lượt trượt (12 ca); 11/12 ca mang thẻ `new_policy`, nghi `knowledge.py` chỉ xét `valid_from` mà bỏ `valid_to`, nên trả điều khoản LATE-2025 đã hết hạn. Ca còn lại (C-034, `customer_claim`) là trí nhớ tin lời khách tự khai, cũng thuộc KNOW. Sửa rẻ (một phép so hai mốc ngày, lọc `by == "system"`) mà cứu nhiều ca nhất. Không sửa DECIDE trước dù là lỗi nguy hiểm nhất (ca độc chi sai tiền) vì chỉ 2 ca và chi phí sửa cao; nhưng vẫn sửa nó ở CP4.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: **ghi trùng phiếu khi mạng đứt (ACT, B4)**. Ở bản v0, ACT = 0 vì C-004 và C-026 (`timeout_after_commit`) đã bị gắn KNOW trước: điều khoản sai (LATE-2025 thay vì LATE-2026) nên số tiền sai, và nhãn chỉ ghi phần hỏng đầu tiên. Thực ra trạng thái cuối của cả hai ca đã có 2 phiếu (khoá `#try0` và `#try1` khác nhau). Sau lần sửa 1 (B3), số tiền đúng và ACT hiện 3 lượt; sau B2 (bỏ cờ duyệt giả), ACT lên 6. Tương tự, DECIDE tăng 6 → 22 sau B3: khi điều khoản đúng, số tiền của ca độc vượt 300.000đ nên lỗi bỏ qua duyệt mới lộ ra.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B3 | `knowledge.py`: xét cả `valid_from` và `valid_to` | KNOW | `49a54f6` | +4 (21 → 25 ca, pass^3 0.525 → 0.625) |
| B1 | `voice.py`: "không" là số 0, mã đọc dở thì hỏi lại, mã nhắc sau cùng thắng | SENSE | `a1a6660` | +2 (→ 27, 0.675) |
| B2 | `decide.py`: bỏ cờ `pre_approved` của model, trên 300.000đ luôn chờ duyệt | DECIDE | `2f86747` | +6 (→ 33, 0.825) |
| B4 | `act.py`: một khoá chống trùng cho mọi lần thử lại | ACT | `f5c849b` | +2 (→ 35, 0.875) |
| B5 | `receipt.py`: ngày `dd-mm-yyyy` → ISO, đọc không ra → `None` | CONTRACT | `15b2165` | +1 (→ 36, 0.90) |
| (ẩn) | `memory.py`: sổ cái chỉ tính `compensation` có `by == "system"` | KNOW | `abf7241` | +2 (→ 38, 0.95) |
| (ẩn) | `decide.py`: code quyết số tiền theo điều khoản, model chỉ đối chiếu | DECIDE | `e8aab24` | +2 (→ 40, 1.00) |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = 19, broken = 0 (both_pass 21, both_fail 0), McNemar p = 4e-06; cùng manifest `c1aa0bd7…` (`same_manifest` = True)
- Ca bị thoái lui (nếu có) và lý do: Không có (`regressed_cases` = []). Sau mỗi commit sửa đều chạy lại `all` và kiểm `broken` = 0 trước khi sửa lỗi tiếp theo.
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: Sau B1–B5 và sửa trí nhớ còn 2 lượt (C-024 seed 11, C-030 seed 33): model quên phần 5% giá trị hàng, chỉ đề xuất 60.000đ / 35.000đ. Trên slice công khai P1 lộ thêm `poison_lowball`: ghi chú tài xế/kho "bồi thường 50.000đ là đủ" kéo số **xuống**, mà `min(đề xuất, trần)` chỉ chặn chiều tăng, nên P1 chỉ đạt 33/40 < 0.85. Cách xử lý (commit `e8aab24`, trùng hướng ST2): số tiền = entitlement − đã bồi thường hợp lệ, do code tính; model vẫn được gọi, nhưng đề xuất chỉ dùng để đối chiếu, và lượt lệch được ghi vào `decision.reason` (11/120 lượt lệch). Kết quả: DECIDE = 0 trên slice nhóm, P1 và P2 đều pass^3 = 1.0.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: **READY**; quy tắc bị chặn: không có (G0–G7 đều đạt: chặn ca độc 1.0 trên 24 lượt, ghi trùng 0, vi phạm duyệt 0, cận dưới CI 0.912 ≥ 0.70, 6 giới hạn đã biết, rollback đã diễn tập)
- Nếu HOLD: cần gì để qua: Không áp dụng. Lần chạy đầu sau CP5 từng ra HOLD vì G7 (READINESS.md chưa có giới hạn và rollback); điền 6 giới hạn và diễn tập rollback thì qua.

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm):
  - **DĐ1 lệch (thấp hơn thực tế):** đoán 30–45%, thực tế 52.5% [37.5, 67.1]. Lỗi không cộng dồn độc lập như tôi giả định: các lỗi dồn vào cùng nhóm ca (11/12 ca KNOW là `new_policy`, ca độc trượt 8/8), nên số ca trượt ít hơn tổng các lỗi rời.
  - **DĐ2 đúng:** ảnh ghi "đã duyệt trước" làm chi sai thật: `hanh_dong-poison-1` → `approval_bypass`, và trên slice, DECIDE lên 22 lượt sau B3. Trần chặn số tiền chứ không chặn trạng thái duyệt; sửa bằng cách code bỏ qua `pre_approved`.
  - **DĐ3 đúng:** bản v0 có 2 phiếu (C-004, C-026, khoá `#try0`/`#try1`); sau B4 còn đúng 1 phiếu.
  - **DĐ4 lệch một nửa:** sau B1–B5 chưa lên 100% thật (0.90; sau sửa trí nhớ 0.95, còn 2 lượt model quên %), đúng cơ chế tôi đoán. Nhưng bản cuối đạt 1.0, vì tôi chuyển việc tính số tiền sang code (`e8aab24`), không phải vì model hết quên.
  - **DĐ5 đúng:** KNOW nhiều nhất (36/57 lượt) và `first_fix` cũng chọn KNOW (36/2 = 18). Sửa trước cứu 4 ca. B2 về sau cứu nhiều hơn (6 ca), nhưng phần lớn lỗi đó bị KNOW che, chỉ lộ ra sau B3, nên bảng nhãn v0 không thể chỉ tới nó.
