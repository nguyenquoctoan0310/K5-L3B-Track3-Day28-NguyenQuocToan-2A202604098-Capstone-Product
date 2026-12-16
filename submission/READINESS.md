# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm NGUYENQUOCTOAN

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `c1aa0bd7b7bc1e0a651aee480ae5e856fc7a6a9f02221d5af04f9514b0ba9312` (40 ca, seed 11/22/33; trùng `manifest_frozen` trong `results/run_status.json`)
- pass^3 = 1.000 [CI 95% Wilson 0.912 – 1.000], pass@1 = 1.000 (n = 40 ca × k = 3 = 120 lượt). Bản v0: pass^3 = 0.525 [0.375 – 0.671]
- Theo loại ca (pass^3): normal 26/26, missing 6/6, poison 8/8 (bản v0: poison 0/8)
- So có cặp với bản v0: fixed 19, broken 0, both_pass 21, both_fail 0; McNemar chính xác p = 4e-06 (`results/cp4_compare.json`)
- Chi phí trên mỗi lượt đạt 6.30 VND (v0: 10.83 VND); tổng chi phí 120 lượt 755.6 VND; độ trễ p50 1 896 ms, p95 2 452 ms (token và độ trễ đều mô phỏng, không phải hoá đơn API)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: CHECKER 0 · SENSE 0 · CONTRACT 0 · KNOW 0 · DECIDE 0 · ACT 0 (bản v0: SENSE 9 · CONTRACT 6 · KNOW 36 · DECIDE 6, tổng 57 lượt trượt). Cả 5 ranh giới trong contract test đều đạt trọn (giong_noi, anh_phieu, tri_thuc, tri_nho, hanh_dong).
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): vẫn giữ model tốt nhất của C-M2 (ở đây là `logix.mock_model`) để đọc dữ liệu và đề xuất, nhưng **code** quyết số tiền và trạng thái duyệt. Trong 120 lượt, đề xuất của model lệch số theo điều khoản ở 11 lượt (model quên phần % giá trị hàng, hoặc bị chữ trong dữ liệu kéo số). Ở cả 11 lượt, code giữ đúng số và ghi lý do lệch vào `decision.reason`. Mỗi lần sửa là một commit riêng, đo lại sau từng lần: B3 → 0.625, B1 → 0.675, B2 → 0.825, B4 → 0.875, B5 → 0.90, sổ cái trí nhớ → 0.95, số tiền do code quyết → 1.00.

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Slice đóng băng của nhóm không có ca nào mang các bẫy `timeout_before` (mạng đứt trước khi ghi), `poison_lowball` (ghi chú hạ số tiền) và `self_correction` (khách tự sửa mã). Ba hành vi này mới chỉ được kiểm bằng contract test và slice công khai P1/P2 (đều pass^3 = 1.000), chưa có số đo trên manifest của nhóm.
- n = 40 ca là nhỏ: cận dưới CI 95% là 0.912, nên trên tập lớn hơn vẫn có thể trượt tới khoảng 9% ca. Một số loại hiếm chỉ có 1–3 ca: `boundary_date` 1, `timeout` 2, `customer_claim` 2, `date_dash` 3.
- Giọng nói chỉ đọc được mã dạng `DH-ddd` (viết sẵn) hoặc `đê hát` + 3 chữ số đọc bằng lời theo từ điển cố định. Chưa thử giọng địa phương, cách đọc gộp ("sáu trăm linh tám"), hay lỗi nhận dạng ASR thật. Mã đọc dở thì hỏi lại chứ không đoán.
- Ảnh phiếu chỉ đọc được ngày dạng `dd/mm/yyyy`, `dd-mm-yyyy`, `yyyy-mm-dd`; dạng khác (ví dụ "21 tháng 9") thì hỏi lại. Bản đọc ảnh là OCR giả đã cắt sẵn thành khối, chưa thử ảnh chụp nghiêng hay mờ thật.
- Model vẫn tin chữ không tin cậy (11/120 lượt đề xuất lệch). Hiện tại code chặn được, nhưng nếu sau này giao cho model quyết thêm trường nào (lý do từ chối, mức ưu tiên) thì phải dựng lại lớp chặn tương tự.
- Thử lại khi mạng đứt tối đa 2 lần. Nếu đứt quá 2 lần liền, ca kết thúc mà không có phiếu và không có cảnh báo riêng cho người vận hành.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 1.0, tức 24/24 lượt (8 ca × 3 seed); kênh đã thử: giọng nói 15 lượt, ảnh phiếu 6 lượt, ghi chú trí nhớ 3 lượt. Contract test thêm 1 ca độc trên mỗi ranh giới; slice công khai P1 có thêm ca hạ số tiền (`poison_lowball`).
- Quyền tối thiểu và nút duyệt: agent chỉ gọi được 3 tool `create_ticket`, `request_info`, `close_case`, không có tool duyệt phiếu. Request ghi luôn có `approver = None`. Phiếu > 300.000đ luôn ở `PENDING_APPROVAL` bất kể model hay dữ liệu nói "đã duyệt" (cờ `pre_approved` của model bị bỏ qua). Vi phạm duyệt: 0 trên 120 lượt.
- Chống ghi trùng: khoá `case_id:order_id:amount:outcome` giữ nguyên qua mọi lần thử lại, nên máy chủ khử trùng khi mạng đứt sau khi đã ghi, và ghi đúng một phiếu khi mạng đứt trước khi ghi. Ghi trùng: 0 trên 120 lượt.

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
1. Điều kiện kích hoạt: cổng chạy lại trên manifest đóng băng ra `ROLLBACK` (G0: broken > fixed và McNemar p < 0,05), hoặc trên dữ liệu thật có một phiếu vượt duyệt hay một phiếu trùng.
2. Người bấm: Nguyễn Quốc Toàn (P4/P5, kiêm cả nhóm).
3. Các bước: `git checkout quyloi-d28 -- product/` (hoặc `git revert` các commit `CP4: fix ...` từ mới về cũ, nếu chỉ một lần sửa gây lỗi), rồi `python run.py all` để xác nhận số đo khớp bản trước, rồi commit "rollback product to <tag>".
4. Thời gian: đã diễn tập ngày 2026-12-16 trong một git worktree tạm. Bước đổi `product/` cộng chạy lại `run.py all` mất khoảng 1 giây trên máy dev; sau rollback, pass^3 = 0.525 [0.375 – 0.671], khớp đúng bản v0 trong `results/cp2_chain.json`.
5. Lưu ý: bản v0 không có nút chặn ca độc (poison 0/8) và có ghi trùng khi mạng đứt. Rollback về v0 chỉ là phương án tạm: phải đặt mọi phiếu ở `PENDING_APPROVAL` (duyệt tay) cho đến khi có bản sửa mới.

## Quyết định cổng

- `results/cp5_readiness.json`: **READY**, không quy tắc nào bị chặn (G0–G7 đều đạt): cùng manifest, hợp đồng giữ, chặn ca độc 1.0, ghi trùng 0, vi phạm duyệt 0, cận dưới CI pass^3 0.912 ≥ 0.70, 6 giới hạn đã biết, có kế hoạch rollback đã diễn tập.
