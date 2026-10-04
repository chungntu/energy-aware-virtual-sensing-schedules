# Companion paper A — Compressive virtual sensing when surviving sensors record only part of the time

Tách ra từ bài chính (`../hardanger-recoverability-limit/`, mục 6.4 cũ) ngày 24/09/2026 để bài chính gọn. Mọi kết quả và mã ở thư mục bài chính; thư mục này chỉ giữ ý tưởng, trạng thái và danh sách việc.

> **Cập nhật 02/10/2026:** đã thử khả thi; xem `FEASIBILITY_TEST.md` (mã và kết quả ở `feasibility/`). Tóm tắt: con số 16.5× giảm còn khoảng 4× khi baseline công bằng; kết quả HBTA "CS-DCT thắng 10–14×" không đứng được ở nút mất khi so với Gauss liên hợp có nugget chọn bằng CV trên dữ liệu lành (hai bên ngang nhau, 15–21/32 ô; thưa nhỉnh hơn ≤ 15 % khi mất rải rác, tương quan tốt hơn 1.1–1.6× khi mất theo cụm); thông điệp "thưa theo thời gian khi băng hẹp" bỏ. Trên cùng HBTA, cùng trạng thái hư hại (P2_DS1–8, phương Z), đổi kích thích từ quét sine (SM) sang nhiễu (NM) thì CS-DCT đi từ hoà sang hỏng hẳn (Gauss liên hợp tốt hơn 19–109×). Đây là trục rộng băng ↔ băng hẹp trong một kết cấu (mục 9 của FEASIBILITY_TEST). Đóng góp mới đề xuất: dùng r_cs để thiết kế lịch bật/tắt theo ngân sách pin. Với ràng buộc một cụm mỗi nút mỗi chu kỳ (dùng được trên phần cứng), lịch thiết kế tốt hơn lịch so le 1.35–1.54× trên cả Hardanger và HBTA, với số lần đánh thức bằng hoặc ít hơn; thứ tự r_cs đúng 277/280 cặp (mục 10 của FEASIBILITY_TEST). Khi đưa chi phí đánh thức c vào năng lượng, lịch thiết kế có tính c tốt hơn so le 2.1–7.9× ở c ≥ 8, và tốt hơn quy tắc "gom vào ít nút" ngây thơ 1.24–1.93× (mục 11). Thư mục bài chính nay là `../VS3_hardanger_recoverability_limit_compressive_virtual_sensing/`.

## Câu hỏi
Khi các cảm biến sống chỉ ghi một phần mẫu (q = 50 %, 25 %, 10 %) để tiết kiệm pin, và đồng thời một số cảm biến mất hẳn, prior nào tái tạo đúng: tương quan (Gauss liên hợp không gian × thời gian) hay thưa theo tần số (CS cổ điển)? Và chỉ số tiên nghiệm nào dự đoán được sai số?

## Kết quả đã có (đủ để viết bản đầu)
- Hardanger (2 Hz, buffeting rộng băng, cửa sổ 64 mẫu): Gauss liên hợp thắng CS-DCT + filter và nội suy + filter ở 72/72 ô, trung vị 16.5× (5–43×); Nina ở q = 0.1 còn 0.10 ngang / 0.21 đứng; chỉ số r_cs xếp hạng 96 ô với Spearman 0.996. File: `../hardanger-recoverability-limit/results/cs_framing/compressive_virtual_sensing_hardanger.json`, mã `code/compressive_virtual_sensing.py` (chạy 2 h 38 trên máy mạnh).
- HBTA (100 Hz, quét sine băng hẹp, cửa sổ 512 mẫu): khôi phục từng kênh sống bằng OMP-DCT tốt hơn prior Gauss theo thời gian 10–14× (lành) và 4–6× (oracle); sau FIR không gian, sai số nút mất ở q = 0.5 là 0.031 ≈ đủ mẫu 0.023. File: `results/cs_framing/hbta_cs_dct_longwindow*.json`, mã `code/hbta_cs_dct_longwindow*.py`. Gauss thích nghi từ mẫu thưa bất ổn số (bỏ).
- Báo cáo: `../hardanger-recoverability-limit/REPORT_cross_dataset.md` §15, §15b. Hình nháp: `../VS3_hardanger_recoverability_limit_compressive_virtual_sensing/manuscript/figures/companion/fig_part_time_sampling.png`, vẽ bởi `fig11()` trong `code/make_paper_figures.py` của VS3. Trước đây file tên là `fig11_part_time_sampling`; bản thừa đã xóa ngày 02/10/2026.

## Thông điệp dự kiến
Tương quan giữa các cảm biến ở mọi kết cấu; thưa theo tần số theo thời gian chỉ khi tín hiệu băng hẹp và cửa sổ đủ dài; một khung chỉ số cho cả hai chiều.

## Việc cần làm trước khi viết
1. Bản đủ cỡ trên HBTA: 40 bản ghi, q = 0.5/0.25/0.1, 12 mẫu mất (≈8 h máy này, 2–3 h máy mạnh; cần copy `data_100Hz.h5` 2.5 GB và sửa đường dẫn trong `run_hbta.py`).
2. Thêm một kết cấu trung gian (Route 345 128 Hz hoặc LUMO 51.6 Hz) để thấy chuyển tiếp rộng băng → băng hẹp.
3. Định nghĩa chỉ số tiên nghiệm cho phần thưa theo thời gian (độ tập trung phổ / số atom cần) và kiểm định như r_cs.
4. Gauss liên hợp cửa sổ dài không giải trực tiếp được (58 × 512 chiều): thử nghiệm dạng tách (Kronecker) hoặc miền tần số.

## Tài liệu
Nhóm A–C trong `../hardanger-recoverability-limit/references/` (Yu & Sapiro 2011; Duarte & Baraniuk Kronecker CS 2012; Wu & Verdú 2010/2012) và nhóm D (CS trong SHM: Huang & Beck; Bao–Tang–Li).
