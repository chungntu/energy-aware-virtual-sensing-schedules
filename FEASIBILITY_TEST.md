# Thử khả thi bài đồng hành A (02/10/2026)

Mục đích: trước khi làm tiếp danh sách việc trong `PAPER_CONCEPT.md` (nay ở `un_use/`), kiểm tra xem các kết quả "đã có" có đứng vững trước những câu hỏi reviewer chắc chắn sẽ hỏi không.

**TRẠNG THÁI: XONG (02/10/2026).** Test 1 (Hardanger), test 2 (HBTA q = 0.25 và 0.5, nugget 1e-2), chẩn đoán nugget, test 3 (thiết kế lịch) và **bước 1** (chọn nugget bằng CV trên dữ liệu lành, mục 7) đều đã chạy đủ. Bảng dưới đây đã cập nhật theo bước 1.

## KẾT LUẬN KHẢ THI (tóm tắt, đọc phần này trước)

**Khả thi, nhưng phải đổi thông điệp và chuyển trọng tâm đóng góp.** Cụ thể:

> **Cập nhật 03/10/2026, 21:30 (mục 19):** đã sửa lỗi tính năng lượng và chạy lại mục 11, 11.2, 12, 14, 17. Lợi ích ở c ≥ 8 tăng (c = 8: 2.1–2.9×; c = 32: 2.4–17× so với so le, 84/84 ô); chu kỳ dài hơn cửa sổ KHÔNG còn có lợi cho lịch thiết kế; độ bền vẫn 109/112 ô. Các con số c ≥ 8 và chu kỳ trong các mục 11, 12, 14, 17 bên dưới là số cũ.

| Khẳng định trong PAPER_CONCEPT | Sau khi thử | Bằng chứng |
|---|---|---|
| Gauss liên hợp thắng CS/nội suy ở 72/72 ô, trung vị 16.5× | **Đúng về hướng, sai về độ lớn.** Vẫn thắng 90/90 ô, nhưng so với baseline công bằng (FIR huấn luyện lại, Gauss tuần tự, SOMP) chỉ còn **trung vị 4×** (1.7–20×). Với nugget chọn bằng CV trên dữ liệu lành, vẫn thắng 90/90 ô, gấp khoảng 3–5× | mục 2, 7.2 |
| r_cs xếp hạng 96 ô với Spearman 0.996 | **Đúng nhưng gần như tự hiển nhiên**, vì r_cs là NMSE tự dự đoán của chính mô hình (lần này 0.990, NMSE/r_cs = 0.85). Trên HBTA thì **đánh giá thấp 4.7–7×** do tín hiệu không dừng | mục 1, 2, 3.2 |
| HBTA: CS-DCT tốt hơn Gauss 10–14×, "thưa theo thời gian khi băng hẹp" | **Sai về độ lớn.** Con số 10–14× là do so với Gauss *theo thời gian từng nút*. So với Gauss *liên hợp* có nugget chọn trung thực (CV trên dữ liệu lành, mục 7), hai bên **ngang nhau**: q = 0.25 Gauss thắng 19–21/32 ô có năng lượng, q = 0.5 thắng 15–17/32. Mất theo cụm hoặc cả tường bên: Gauss tốt hơn 1.1–1.6×. Mất rải rác: CS-DCT nhỉnh hơn 2–14 %. Con số 28/32 ở mục 3.2 có phần do chọn nugget trên test. CS-DCT tốt hơn hẳn ở việc khôi phục *nút sống* khi q = 0.5 (1.6–2.4×) | mục 3, 7.2 |
| Thông điệp "tương quan ở không gian, thưa ở thời gian" | **Sửa lại.** Prior tương quan không gian × thời gian là lựa chọn an toàn: rộng băng thì thắng 1–2 bậc độ lớn (Hardanger 3–5× so với baseline công bằng; HBTA NM 19–109× so với CS-DCT); băng hẹp thì hoà hoặc thắng. Thưa theo tần số chỉ cạnh tranh khi băng hẹp, chưa bao giờ thắng rõ (tốt nhất nhỉnh ≤ 15 % khi mất rải rác). r_cs dùng để thiết kế lịch | mục 5, 7.2, 9.2 |
| (mới) Bộ lai CS-DCT + Gauss liên hợp (HBTA) | **Có ích nhưng không phải lời giải.** Gauss liên hợp + CS điền (nhiễu không đồng nhất) thắng Gauss thuần ở 64/64 cặp trên bản ghi hư hại. Biến thể tốt nhất (CS điền + FIR32 có mô hình nhiễu) tốt hơn CS-DCT cũ 1.0–4.3×, nhưng phần lớn là do điều chuẩn trước độ lệch do hư hại; trên bản ghi lành với mất rải rác nó kém khoảng 2×. Vấn đề gốc trên HBTA là độ lệch phân bố, không phải chọn prior | mục 8 |
| (mới) Tương phản rộng băng ↔ băng hẹp ngay trong HBTA | **Kết quả sạch nhất của cả đợt.** Trên 8 trạng thái hư hại, cùng vị trí máy kích (P2_DS1–8, phương Z), chỉ đổi kiểu kích thích. **NM (nhiễu):** CS-DCT hỏng hẳn (NMSE 0.35–2.4); Gauss liên hợp tốt hơn **19–109×** (8/8 bản ghi ở mọi ô) và chỉ kém mốc FIR đủ dữ liệu 1.05–3×. **SM (quét sine):** CS dùng được nhưng Gauss liên hợp vẫn bằng hoặc tốt hơn biến thể CS tốt nhất (0.9–1.9×). Trục này cô lập đúng một biến, nên có thể thay việc thêm kết cấu thứ ba | mục 8.3, 9 |
| (mới) Nugget | **Phải chọn bằng CV theo nhóm điều kiện trên dữ liệu lành; không có quy tắc chung cho mọi kết cấu.** Hardanger: quy tắc theo SNR (ν₀ = 1e-4 cho ngang, 3e-4 cho đứng) hợp mọi chế độ gió. HBTA: cố định 3e-4 tốt hơn quy tắc SNR, vì sai số do lệch mô hình | mục 7 |
| (mới) r_cs thiết kế lịch bật/tắt theo ngân sách pin | **Kết quả mới mạnh nhất.** Khe tự do: tốt hơn lịch so le 1.6–3.2× và đồng bộ 4–19× ở cùng năng lượng (Hardanger), nhưng đánh thức nút rất nhiều lần. **Có ràng buộc một cụm mỗi nút mỗi chu kỳ (dùng được trên phần cứng):** tốt hơn so le 1.35–1.54× (trung vị; tối đa 2.4×) với số lần đánh thức bằng hoặc ít hơn, trên **cả Hardanger lẫn HBTA** (bản ghi hư hại NM và SM); thứ tự r_cs đúng 277/280 cặp lịch. Trên HBTA, duty cycle đồng bộ là thảm hoạ (NMSE 0.6–0.9). **Khi tính chi phí đánh thức c vào năng lượng** (E = số mẫu + c·số lần đánh thức, cùng ngân sách): lịch thiết kế có tính c tốt hơn so le 1.6–1.8× (c = 2), 2.1–2.6× (c = 8), 2.2–7.9× (c = 32), thắng ở 84/84 ô. Nó vẫn tốt hơn quy tắc "gom vào ít nút" ngây thơ (dù baseline được chọn k tốt nhất trên test) 1.24–1.93×. Cấu trúc tối ưu tự nhiên là ít nút, mỗi nút một cụm dài. **Chu kỳ là biến thiết kế:** P tối ưu tăng theo c và giảm theo tốc độ dao động. Hardanger với c = 32: 7.8× (P = 64) lên 14.5× (P = 512); HBTA thích P = 64 khi c ≤ 8 | mục 5b, 10, 11, 12 |

Việc cần làm nếu viết bài (thay cho danh sách việc trong PAPER_CONCEPT):
1. ~~Chọn nugget bằng cross-validation trên dữ liệu lành~~ **XONG 02/10, mục 7.** ~~Bộ lai CS-DCT + Gauss liên hợp trên HBTA~~ **XONG 02/10, mục 8.** Mới phát sinh: (a) ~~Gauss liên hợp so với CS-DCT trên bản ghi hư hại NM và SM của HBTA~~ **XONG 02/10, mục 9**; (b) phát hiện độ lệch phân bố lúc vận hành (tỉ số sai số thực/dự đoán, VS5) để tăng điều chuẩn khi cần.
2. ~~Thiết kế lịch có ràng buộc theo cụm, thử thêm trên HBTA~~ **XONG 03/10, mục 10.** ~~Đưa chi phí đánh thức vào hàm mục tiêu~~ **XONG 03/10, mục 11.** ~~Thử chu kỳ dài hơn cửa sổ~~ **XONG 03/10, mục 12.** ~~Đo c thực tế từ datasheet~~ **XONG 03/10, mục 15:** c ≈ t_đánh_thức × f_s. Hardanger, ngủ sâu: c ≈ 2–4 (trong lưới). HBTA, ngủ nhẹ: c ≈ 1–2 (trong lưới). HBTA, ngủ sâu: c ≈ 90–200, ngoài lưới; cần lập lịch phiên đo theo phút và bộ ước lượng cửa sổ dài.
3. Bản Gauss liên hợp mở rộng được (Kalman smoother với mô hình VAR, hoặc CG + FFT cho ma trận Toeplitz khối) để chạy cửa sổ dài và đủ 40 bản ghi HBTA. Đây là lời giải cho mục 4 của danh sách cũ.
4. Thêm một kết cấu trung gian (Route 345 hoặc LUMO), như mục 2 của danh sách cũ, để có ít nhất 3 kết cấu cho phần thiết kế lịch. *Cập nhật sau mục 9:* trục rộng băng ↔ băng hẹp đã có trong HBTA (NM ↔ SM), nên kết cấu thứ ba chỉ còn cần cho phần thiết kế lịch, không còn cần cho trục này.
5. Trích và phân biệt: Klis & Chatzi; Distributed CS cho SHM không dây (Sensors 2023); Wan & Ni 2019 (multi-task GP); Krause–Singh–Guestrin 2008.

## 0. Môi trường, mã, dữ liệu

- Máy này không có numpy. Đã tạo venv riêng (Python 3.12 + numpy 2.5, scipy 1.18, h5py 3.16, matplotlib) trong thư mục tạm của phiên. Muốn chạy lại thì `pip install numpy scipy h5py matplotlib`.
- Mã: `feasibility/code/`. Các script import `fir_index.py`, `recoverability_core.py`, `run_hbta.py` từ bài chính `../VS3_hardanger_recoverability_limit_compressive_virtual_sensing/code/`; đường dẫn tuyệt đối được ghi trong biến `MAIN`. Mỗi script ghi JSON vào thư mục con `out/` cạnh nó, sau đó được chép sang `feasibility/results/`.
  - `feasibility_test.py <y_lateral|z_vertical> <n_test> <n_train_rt>`: Hardanger, thêm baseline mạnh và kiểu lấy mẫu theo cụm.
  - `hbta_joint_test.py <q> [nugget]`: HBTA, Gauss liên hợp không gian × thời gian so với CS-DCT từng nút. Mặc định nugget 1e-6; bản dùng trong kết luận là 1e-2. Hiệp phương sai được cache trong `out/hbta_cov_cache.npz`.
  - `hbta_nugget_diag.py`: chẩn đoán hệ số ổn định (nugget) và năng lượng đoạn trên HBTA.
  - `design_test.py <axis>`: dùng r_cs để thiết kế lịch bật/tắt.
  - `summarize_hardanger.py <dir>`, `summarize_hbta.py <dir> <file.json>`: tạo bảng tổng hợp.
- Dữ liệu: Hardanger lấy từ cache 2 Hz của bài chính. HBTA lấy từ `E:\09 VERY BIG DATA\05_Bridge_Hell_Railway_Truss\DATA\data_100Hz.h5` (có sẵn trên máy này, không cần copy).

## 1. Ba điểm yếu đọc ra từ mã gốc (`code/compressive_virtual_sensing.py`)

1. **Baseline yếu.** CS-DCT và nội suy đều đi kèm FIR được huấn luyện trên dữ liệu *sạch*. Khi đầu vào là tín hiệu đã khôi phục (có sai số), FIR khuếch đại sai số đó, nên NMSE vượt 1. Vì vậy con số "16.5×" phần lớn đến từ việc baseline bị đặt sai, chưa phản ánh việc "prior tương quan tốt hơn prior thưa". Ngoài ra chưa có CS thưa chung giữa các nút (DCS/SOMP), dù văn liệu đã có (Distributed CS for wireless SHM, Sensors 2023).
2. **r_cs gần như tự hiển nhiên.** r_cs = tr(hiệp phương sai hậu nghiệm)/tr(hiệp phương sai tiên nghiệm) chính là NMSE mà mô hình Gauss *tự dự đoán* cho chính bộ ước lượng gauss_joint. Spearman 0.996 vì vậy chỉ cho thấy mô hình hiệu chỉnh tốt trên bão mù; không nên trình bày nó như phát hiện một "chỉ số" mới. Muốn r_cs có giá trị riêng thì phải dùng nó để **ra quyết định**: thiết kế lịch lấy mẫu, chọn q, quyết định khi nào chuyển sang prior thưa.
3. **So sánh trên HBTA lệch.** CS-DCT từng nút được so với Gauss **chỉ theo thời gian, từng nút**, chứ không phải Gauss liên hợp. Vì vậy câu "thưa thắng ở chiều thời gian khi tín hiệu băng hẹp" chưa được kiểm chứng ở cùng điều kiện với Hardanger.

Thêm một điểm thực tế: lấy mẫu ngẫu nhiên từng mẫu khó làm trên nút không dây. Trong thực tế người ta bật/tắt theo cụm (duty cycle), nên đã thêm hai kiểu lấy mẫu theo cụm (mục 2).

## 2. Test 1: Hardanger, baseline công bằng và lấy mẫu theo cụm (`feasibility_test.py`)

Thiết lập giữ như bài gốc: WIN = 64, LFIR = 16, train = 307 bản ghi lành, test = StormOle + StormUrd, nhưng chỉ lấy 13 trên 26 bản ghi (cách một lấy một). Mẫu mất gồm Nina thật, một bên đông, và 3 mẫu ngẫu nhiên k = 8. Mọi phương pháp dùng chung mặt nạ và được chấm trên cùng đoạn [16, T − 16).

Các phương pháp:
- `gauss_joint`: như bài gốc.
- `gauss_spatial`: Gauss có điều kiện tại từng thời điểm, chỉ dùng hiệp phương sai trễ 0.
- `seq_gauss_fir`: Gauss theo thời gian từng nút, sau đó FIR.
- `interp_fir_rt`: nội suy, sau đó FIR **huấn luyện lại** trên 60 bản ghi lành đã che mặt nạ và nội suy giống hệt lúc test.
- `cs_dct_fir`: OMP từng nút, sau đó FIR (như bài gốc).
- `somp_fir`: CS thưa chung (cùng support DCT cho mọi nút sống), sau đó FIR.

Các kiểu lấy mẫu:
- `random`: Bernoulli từng mẫu, như bài gốc.
- `burst_stag`: mỗi nút ghi một cụm liên tục dài q·64 mẫu trong mỗi chu kỳ 64 mẫu, pha ngẫu nhiên khác nhau giữa các nút.
- `burst_sync`: như trên nhưng mọi nút cùng pha. Đây là duty cycle "ngây thơ".

### 2.1 Mẫu Nina thật (đủ 13 bản ghi), NMSE trung vị

| Trục | Lấy mẫu | q | r_cs | gauss_joint | best fair baseline | tên | gấp | cs_dct_fir (gốc) | somp_fir | gauss_spatial |
|---|---|---|---|---|---|---|---|---|---|---|
| đứng | random | 0.5 | 0.055 | **0.042** | 0.165 | interp_fir_rt | 3.9× | 1.44 | 0.53 | 0.94 |
| đứng | random | 0.25 | 0.114 | **0.089** | 0.355 | interp_fir_rt | 4.0× | 2.76 | 1.23 | 0.97 |
| đứng | random | 0.1 | 0.274 | **0.214** | 0.636 | interp_fir_rt | 3.0× | 3.46 | 2.06 | 0.99 |
| đứng | burst_stag | 0.5 | 0.071 | **0.053** | 0.240 | interp_fir_rt | 4.5× | 1.91 | 0.84 | 0.94 |
| đứng | burst_stag | 0.25 | 0.134 | **0.106** | 0.419 | interp_fir_rt | 3.9× | 3.10 | 2.84 | 0.97 |
| đứng | burst_stag | 0.1 | 0.332 | **0.271** | 0.671 | interp_fir_rt | 2.5× | 4.11 | 3.60 | 0.99 |
| đứng | burst_sync | 0.5 | 0.136 | **0.114** | 0.268 | seq_gauss_fir | 2.4× | 1.58 | 0.74 | 0.94 |
| đứng | burst_sync | 0.25 | 0.326 | **0.281** | 0.525 | interp_fir_rt | 1.9× | 2.64 | 1.27 | 0.97 |
| đứng | burst_sync | 0.1 | 0.450 | **0.403** | 0.743 | interp_fir_rt | 1.9× | 3.76 | 1.83 | 0.99 |
| ngang | random | 0.5 | 0.023 | **0.019** | 0.102 | interp_fir_rt | 5.4× | 0.56 | 0.27 | 0.49 |
| ngang | random | 0.25 | 0.045 | **0.038** | 0.226 | interp_fir_rt | 5.9× | 1.66 | 0.53 | 0.70 |
| ngang | random | 0.1 | 0.117 | **0.103** | 0.436 | interp_fir_rt | 4.2× | 2.95 | 1.09 | 0.85 |
| ngang | burst_stag | 0.5 | 0.028 | **0.023** | 0.203 | seq_gauss_fir | 8.9× | 1.16 | 0.50 | 0.48 |
| ngang | burst_stag | 0.25 | 0.055 | **0.049** | 0.327 | interp_fir_rt | 6.8× | 2.12 | 1.70 | 0.71 |
| ngang | burst_stag | 0.1 | 0.148 | **0.134** | 0.541 | interp_fir_rt | 4.0× | 3.52 | 3.11 | 0.86 |
| ngang | burst_sync | 0.5 | 0.079 | **0.071** | 0.167 | seq_gauss_fir | 2.3× | 1.02 | 0.60 | 0.62 |
| ngang | burst_sync | 0.25 | 0.141 | **0.141** | 0.437 | seq_gauss_fir | 3.1× | 1.93 | 1.28 | 0.81 |
| ngang | burst_sync | 0.1 | 0.265 | **0.267** | 0.664 | interp_fir_rt | 2.5× | 3.11 | 2.00 | 0.92 |

### 2.2 Đủ 5 mẫu mất (XONG 02/10), trung vị theo mẫu mất

Bảng đầy đủ nằm ở `feasibility/results/hardanger_summary.md`; JSON là `feasibility_{y_lateral,z_vertical}.json`. Dưới đây là bản tóm gọn, theo dạng gauss_joint / baseline công bằng tốt nhất / tỉ số:

| Lấy mẫu | q | ngang: gauss_joint | ngang: gấp (min–max) | đứng: gauss_joint | đứng: gấp (min–max) |
|---|---|---|---|---|---|
| random | 0.5 | 0.006 | 10.9× (5.4–13.9) | 0.027 | 5.3× (3.9–5.7) |
| random | 0.25 | 0.021 | 8.1× (5.9–8.5) | 0.084 | 4.1× (3.9–4.6) |
| random | 0.1 | 0.073 | 5.0× (4.2–5.3) | 0.214 | 2.9× (2.7–3.0) |
| burst_stag | 0.5 | 0.009 | 12.3× (8.9–20.5) | 0.039 | 5.8× (4.5–6.8) |
| burst_stag | 0.25 | 0.031 | 9.2× (6.7–10.9) | 0.101 | 4.0× (3.9–4.1) |
| burst_stag | 0.1 | 0.108 | 5.3× (4.0–5.5) | 0.285 | 2.4× (2.3–2.6) |
| burst_sync | 0.5 | 0.055 | 2.3× (2.1–2.5) | 0.111 | 2.3× (2.2–2.6) |
| burst_sync | 0.25 | 0.113 | 2.9× (2.7–3.3) | 0.230 | 2.1× (1.9–2.3) |
| burst_sync | 0.1 | 0.207 | 3.0× (2.5–3.1) | 0.386 | 1.8× (1.7–1.9) |

Ảnh hưởng của lịch lấy mẫu lên NMSE của gauss_joint, tính bằng tỉ số so với random; số trong ngoặc là tỉ số r_cs tính trước:

| q | ngang: so le / random | ngang: đồng bộ / random | đứng: so le / random | đứng: đồng bộ / random |
|---|---|---|---|---|
| 0.5 | 1.29 [1.45] | 8.27 [6.77] | 1.28 [1.29] | 4.09 [3.29] |
| 0.25 | 1.43 [1.34] | 5.34 [4.21] | 1.23 [1.19] | 3.03 [2.62] |
| 0.1 | 1.46 [1.37] | 2.76 [2.41] | 1.23 [1.21] | 1.74 [1.60] |

Tổng: gauss_joint thắng mọi phương pháp khác ở **90/90 ô**, gấp trung vị **4.0×** (1.7–20.5×). Spearman(r_cs, NMSE) = 0.990 trên 90 ô, NMSE/r_cs trung vị 0.85 (r_cs hơi bi quan). r_cs xếp đúng thứ tự đồng bộ/so le ở **30/30 ô**.

Đọc:
- **Kết luận "tương quan liên hợp thắng" đứng vững trên Hardanger (90/90 ô)**, nhưng mức thắng thật so với baseline công bằng là **trung vị 4×** (khoảng 2× khi đồng bộ, 3–12× khi random hoặc so le), không phải 16.5×. Bài phải báo con số này. Con số 16.5× chỉ được nêu kèm câu "so với baseline dùng FIR huấn luyện trên dữ liệu sạch".
- **CS thưa chung (SOMP)** tốt hơn OMP từng nút 2–3× nhưng vẫn thua xa, và ở q ≤ 0.25 thường vẫn có NMSE > 1. Trên tín hiệu rộng băng, thưa sai ở cả hai chiều không gian và thời gian.
- **Chỉ dùng thông tin không gian (gauss_spatial) là vô dụng** (0.5–0.99): toàn bộ giá trị nằm ở tương quan *theo trễ*. Ghép đúng chiều không gian và chiều thời gian là điều kiện bắt buộc, không phải một tinh chỉnh nhỏ.
- **Gauss tuần tự (seq_gauss_fir) thua liên hợp 3–9×**: cùng một prior tương quan, nhưng tách thành hai bước (thời gian rồi không gian) làm mất phần lớn lợi ích.
- **Thiết kế lịch quan trọng ngang chọn phương pháp:** cùng q, *burst so le* chỉ kém random 1.2–1.5×, còn *burst đồng bộ* kém random 1.7–8.3× (càng lớn khi q càng cao). **r_cs, tính trước và không cần dữ liệu test, cho đúng thứ tự ở 30/30 ô, và tỉ số r_cs bám sát tỉ số NMSE thật.** Đây là hướng có giá trị thật cho bài (xem mục 5).
- Lưu ý: Hardanger dùng nugget 1e-6 như bài gốc. Chưa kiểm tra nugget lớn hơn có giúp thêm ở đây không; ở 2 Hz ma trận được điều kiện tốt nên nhiều khả năng không đáng kể.

## 3. Test 2: HBTA, Gauss liên hợp so với CS-DCT (`hbta_joint_test.py`), XONG

Thiết lập: HBTA đứng, 58 nút, 100 Hz, prior từ 10 bản ghi UDS. Dữ liệu test là 5 bản ghi hư hại đầu tiên (đều là quét sine, giống §15b); mỗi bản ghi lấy 3 đoạn 8192 mẫu ở đầu, giữa và cuối quét. Mặt nạ random dùng chung cho mọi phương pháp. So sánh:
- `gauss_joint`: cửa sổ 64 (58 × 64 = 3712 chiều), trượt bước 32, chỉ giữ phần giữa.
- `cs_dct_fir`: OMP từng nút, cửa sổ 512, 32 atom, sau đó FIR L = 8, như §15b.
- `full_fir`: FIR với đủ mẫu, dùng làm mốc.

Từng đoạn, NMSE ở nút mất (full / CS-DCT / Gauss liên hợp):

| q | Đoạn | random_k18 | blob_k18 | side_wall | deck_row |
|---|---|---|---|---|---|
| 0.25 | DS1_SM_Y, đầu quét | 0.67 / 0.81 / 1.18 | 0.91 / 1.38 / 1.70 | 0.54 / 0.70 / 0.88 | 0.53 / 0.97 / 2.03 |
| 0.25 | DS1_SM_Y, giữa | 0.024 / 0.080 / **0.072** | 0.85 / 1.39 / **0.57** | 0.12 / 0.26 / **0.16** | 0.024 / 0.081 / **0.065** |
| 0.25 | DS1_SM_Y, cuối | 0.060 / **0.086** / 0.097 | 0.087 / 0.201 / **0.168** | 0.024 / 0.045 / **0.038** | 0.041 / **0.094** / 0.136 |
| 0.25 | DS1_SM_Z, đầu quét | 0.87 / 1.07 / 1.39 | 1.09 / 1.83 / 2.17 | 0.95 / 1.21 / 1.33 | 0.64 / 1.17 / 1.98 |
| 0.5 | DS1_SM_Y, đầu quét | 0.67 / 0.68 / 0.75 | 0.91 / 0.92 / 1.05 | 0.54 / 0.54 / 0.50 | 0.53 / 0.54 / 0.73 |

Bảng trên dùng nugget 1e-6 (như Hardanger). Lượt này đã bị DỪNG sau khi chẩn đoán dưới đây cho thấy nugget đó bất lợi cho Gauss; phần kết quả đã có được lưu ở `feasibility/results/*nugget1e-6_partial*`.

### 3.1 Chẩn đoán nugget (`hbta_nugget_diag.py`, XONG): DS1_SM_Z, q = 0.25

Nugget (hệ số ổn định, cũng là mô hình nhiễu) được tính theo tỉ lệ với phương sai trung bình của prior. Các số là NMSE ở nút mất.

| Đoạn (năng lượng / prior lành) | Mẫu | full FIR | CS-DCT + FIR | GJ 1e-6 | GJ 1e-4 | GJ 1e-3 | GJ **1e-2** | GJ 3e-2 |
|---|---|---|---|---|---|---|---|---|
| đầu quét (0.005, im lặng) | random_k18 | 0.872 | 1.079 | 1.399 | 1.367 | 1.267 | 1.134 | 1.069 |
| đầu quét | deck_row | 0.641 | 1.181 | 1.983 | 1.900 | 1.667 | 1.349 | 1.189 |
| **giữa quét (3.67, qua cộng hưởng)** | random_k18 | 0.026 | 0.069 | 0.123 | 0.113 | 0.085 | **0.068** | 0.070 |
| **giữa quét** | deck_row | 0.012 | 0.048 | 0.073 | 0.066 | 0.050 | **0.044** | 0.045 |
| cuối quét (0.016, im lặng) | random_k18 | 0.600 | 0.868 | 1.093 | 1.064 | 0.970 | 0.846 | 0.796 |
| cuối quét | deck_row | 0.291 | 0.713 | 1.124 | 1.071 | 0.920 | 0.713 | 0.632 |

Đọc:
- **Đầu và cuối quét gần như im lặng** (0.5 % và 1.6 % năng lượng prior). NMSE > 1 ở đó là do tín hiệu gần như không có, không phải lỗi phương pháp; mọi phương pháp, kể cả FIR đủ mẫu, đều hỏng. Khi tổng hợp phải tách các đoạn này ra theo ngưỡng năng lượng.
- **Với nugget 1e-2, Gauss liên hợp hoà hoặc thắng CS-DCT ở cả 6 ô**, kể cả đoạn băng hẹp có năng lượng (0.068 so với 0.069; 0.044 so với 0.048). Với nugget 1e-6 thì nó thua 1.5–1.8×. Vậy lợi thế của CS-DCT trên HBTA đến từ việc Gauss **thiếu mô hình nhiễu**, không phải từ việc prior thưa vốn tốt hơn.
- Chọn nugget 1e-2 trên bản ghi này rồi chạy lại cả 5 bản ghi (mục 3.2). Lưu ý có thiên lệch chọn tham số nhẹ, vì DS1_SM_Z cũng nằm trong tập test; khi viết bài nên chọn nugget trên dữ liệu lành (ví dụ cross-validation trên UDS).

### 3.2 Chạy lại với nugget 1e-2: q = 0.25 và q = 0.5 (XONG CẢ HAI)

File kết quả là `feasibility/results/hbta_joint_q0.25_nug0.01.json`, bảng tổng hợp ở `hbta_summary_q0.25.md`. Có 15 đoạn (5 bản ghi × đầu/giữa/cuối). Năng lượng đoạn so với prior lành (E/E0) ra đúng như dự đoán: **đầu quét 0.002–0.008, giữa quét 1.07–4.23, cuối quét 0.015–0.078**. "Đoạn có năng lượng" được định nghĩa là E/E0 ≥ 0.05, gồm 8 đoạn: 5 đoạn giữa quét và 3 đoạn cuối quét của các bản ghi SM_Y.

NMSE trung vị ở nút mất, q = 0.25:

| Mẫu | Đoạn | full FIR | CS-DCT + FIR | Gauss liên hợp | GJ tốt hơn CS ở | CS/GJ trung vị |
|---|---|---|---|---|---|---|
| random_k18 | có năng lượng (8) | 0.043 | 0.083 | **0.075** | 6/8 | 1.09× |
| blob_k18 | có năng lượng (8) | 0.447 | 0.688 | **0.223** | 8/8 | 2.18× |
| side_wall | có năng lượng (8) | 0.073 | 0.172 | **0.068** | 8/8 | 1.74× |
| deck_row | có năng lượng (8) | 0.032 | 0.087 | **0.072** | 6/8 | 1.05× |
| random_k18 | tất cả (15) | 0.185 | 0.227 | 0.270 | 9/15 | 1.01× |
| blob_k18 | tất cả (15) | 0.854 | 1.387 | **0.808** | 15/15 | 1.82× |
| side_wall | tất cả (15) | 0.205 | 0.337 | **0.217** | 15/15 | 1.19× |
| deck_row | tất cả (15) | 0.139 | 0.185 | 0.271 | 7/15 | 0.98× |

Phần mẫu bị thiếu của chính các nút sống (NMSE trung vị, tất cả các đoạn): CS-DCT 0.14 so với Gauss liên hợp 0.10–0.14, tức Gauss liên hợp cũng không thua ở việc khôi phục nút sống.

Đọc:
- **Trên tín hiệu băng hẹp (quét sine), Gauss liên hợp có nugget hợp lý bằng hoặc tốt hơn CS-DCT ở 28/32 ô có năng lượng.** Với mẫu ngẫu nhiên và hàng dầm hai bên gần hoà (1.05–1.09×). Với mẫu cụm và tường bên, Gauss tốt hơn 1.7–2.2×; ở mẫu cụm nó còn tốt hơn cả FIR đủ mẫu (0.22 so với 0.45), nhờ ngữ cảnh ±64 trễ so với ±8 của FIR.
- **Vậy kết quả §15b ("CS-DCT tốt hơn Gauss 10–14×") là do so với Gauss *chỉ theo thời gian, từng nút*.** Khi dùng Gauss liên hợp có mô hình nhiễu, ưu thế đó biến mất. Câu "thưa theo tần số khi tín hiệu băng hẹp" trong PAPER_CONCEPT **không đứng được**.
- **r_cs đánh giá thấp nặng trên HBTA:** NMSE/r_cs trung vị = **4.7** ở các đoạn có năng lượng, trong khi Hardanger là 0.85. Nguyên nhân: quét sine không dừng, nên phổ của từng đoạn khác hẳn trung bình lành; r_cs tính từ prior lành vì vậy đúng *thứ hạng* nhưng sai *giá trị tuyệt đối* khi tín hiệu không dừng. Đây là giới hạn phải nói rõ trong bài, đồng thời là chỗ có thể làm thêm: một chỉ số tự kiểm tra từ phần dư trên nút sống, nối với bài đồng hành B.

**q = 0.5 (XONG)**, file `hbta_joint_q0.5_nug0.01.json` và `hbta_summary_q0.5.md`, cùng 15 đoạn và 8 đoạn có năng lượng:

| Mẫu | Đoạn | full FIR | CS-DCT + FIR | Gauss liên hợp | GJ tốt hơn CS ở | CS/GJ trung vị |
|---|---|---|---|---|---|---|
| random_k18 | có năng lượng (8) | 0.043 | **0.049** | 0.054 | 4/8 | 0.98× |
| blob_k18 | có năng lượng (8) | 0.447 | 0.469 | **0.175** | 8/8 | 1.30× |
| side_wall | có năng lượng (8) | 0.073 | 0.087 | **0.044** | 8/8 | 1.18× |
| deck_row | có năng lượng (8) | 0.032 | **0.040** | 0.044 | 0/8 | 0.89× |

Phần mẫu bị thiếu của các nút sống: **CS-DCT 0.040–0.058, tốt hơn Gauss liên hợp 0.067–0.097.** NMSE/r_cs trung vị = 7.0.

Đọc q = 0.5:
- Khi giữ 50 % mẫu, **thưa theo tần số khôi phục chính các nút sống tốt hơn** (1.6–2.4×). Đây là phần còn đúng của §15b.
- Nhưng **ở nút mất, hai cách hoà nhau** (GJ thắng 20/32 ô). CS-DCT + FIR thắng nhẹ khoảng 12 % khi nút mất được nút sống bao quanh tốt (hàng dầm, ngẫu nhiên). Gauss liên hợp thắng 18–60 % khi mất theo cụm hoặc cả tường bên, nơi ngữ cảnh thời gian dài quan trọng hơn.
- **Gộp hai mức q:** trên tín hiệu băng hẹp không có prior nào thắng hẳn. Gauss liên hợp nghiêng hơn khi q thấp (0.25: 28/32 ô) và khi mất theo cụm; CS-DCT nghiêng hơn khi q cao và nút mất phân tán. Một bộ lai (CS-DCT điền nút sống, rồi Gauss liên hợp hoặc FIR có ngữ cảnh dài cho nút mất) có thể lấy được cả hai; chưa thử.
- r_cs đánh giá thấp càng nặng khi q cao (4.7× ở q = 0.25, 7.0× ở q = 0.5).

### 3.3 Đọc sơ bộ cũ (với nugget 1e-6, giữ để đối chiếu)

Ở các đoạn có năng lượng, **Gauss liên hợp ngang ngửa CS-DCT** (thắng 5/8 ô, thua 3/8 ô, chênh trong khoảng 1.5×). Mẫu cụm là ngoại lệ: ở đoạn giữa quét, Gauss liên hợp tốt hơn rõ (0.57 so với 1.39). Nếu xu hướng này giữ đến hết, câu "thưa theo tần số thắng ở chiều thời gian khi tín hiệu băng hẹp" trong PAPER_CONCEPT **sai**. Câu đó chỉ đúng khi so với Gauss *theo thời gian từng nút*, còn so với Gauss *liên hợp* thì hai prior hoà.

## 4. Đối chiếu văn liệu (tìm nhanh 02/10)

Đây là các đối thủ gần mà bài đồng hành A phải trích và phân biệt:
- Klis & Chatzi: spectro-temporal CS cho mạng cảm biến không dây, lấy mẫu ngẫu nhiên dưới Nyquist tại nút. Đây chính là kịch bản "ghi một phần thời gian".
- Distributed CS for wireless SHM, Bayesian phân cấp (Sensors 2023, 23(12):5661): thưa *chung* giữa các nút. Đối thủ trực tiếp của luận điểm "thưa thua tương quan"; test 1 đã có SOMP làm đại diện.
- Wan & Ni (SHM 2019, 18(4):1282–1309): Bayesian multi-task GP để khôi phục dữ liệu SHM. Probabilistic reconstruction for spatiotemporal sensor data with GPR (Probab. Eng. Mech. 2022). Hai bài này cho thấy **bộ ước lượng Gauss không gian × thời gian tự nó không mới**; đóng góp phải nằm ở chỗ khác.
- Staggered transmission / phase-shift scheduling (bằng sáng chế SST protocol): ý tưởng lệch pha nút đã có trong mạng, nhưng chưa gắn với khôi phục khi mất cảm biến và chưa được thiết kế bằng một chỉ số tiên nghiệm.

## 5. Hướng định vị lại (sau test 1–3)

Thông điệp cũ ("tương quan ở không gian, thưa ở thời gian") **không còn đúng** sau test HBTA. Đề xuất thông điệp mới:

> *Khi nút không dây vừa chết vừa phải tiết kiệm pin, giá trị nằm ở việc **ghép không gian và thời gian** bằng thống kê bậc hai từ dữ liệu lành. (i) Bộ ước lượng này tốt hơn mọi quy trình hai bước công bằng khoảng 4× trên tín hiệu rộng băng (Hardanger, 90/90 ô), và ngang CS tốt nhất trên tín hiệu băng hẹp không dừng (HBTA, với nugget chọn trung thực: thắng 15–21/32 ô). Ở đó prior thưa chỉ nhỉnh hơn ≤ 15 % khi nút mất rải rác, còn thua 1.1–1.6× khi mất theo cụm. (ii) Cùng phép tính đó cho ra r_cs, và r_cs **thiết kế** được lịch bật/tắt theo ngân sách pin: tốt hơn lịch so le thông thường 1.6–3.2× và duty cycle đồng bộ 4–19×, ở cùng năng lượng. (iii) Giới hạn: r_cs đúng thứ hạng nhưng đánh giá thấp sai số 5–7× khi tín hiệu không dừng.*

Đóng góp mới nằm ở (ii). (i) là kết quả benchmark trung thực, cần thiết nhưng không mới về phương pháp (GP không gian × thời gian đã có trong văn liệu, xem mục 4).

## 5b. Test 3: r_cs dùng để THIẾT KẾ lịch bật/tắt (`design_test.py`, XONG 02/10)

Thiết lập: Hardanger, 26 bản ghi bão mù, prior từ 307 bản ghi lành. Lịch tuần hoàn chu kỳ 64 mẫu (= cửa sổ), nên mọi cửa sổ có cùng mặt nạ; khi đó r_cs là NMSE kỳ vọng *chính xác* dưới mô hình, và NMSE thật được đo bằng gauss_joint trên bão. Mọi lịch dùng **cùng ngân sách năng lượng**, tức tổng q·64·|A| mẫu mỗi chu kỳ:
- `burst_sync`: mọi nút ghi cùng một cụm liên tục, cùng pha.
- `burst_stag`: cụm liên tục, pha ngẫu nhiên khác nhau giữa các nút (trung vị của 5 lần rút).
- `burst_opt`: cụm liên tục, pha chọn bằng coordinate descent trên r_cs.
- `slots_greedy`: chọn tham lam từng (nút, khe thời gian) làm giảm nhiều nhất tr(phương sai hậu nghiệm của nút mất); tốc độ lấy mẫu giữa các nút vì vậy không đều.

NMSE thật trên bão mù; trong ngoặc là r_cs tính trước:

| Trục | Mẫu mất | q | đồng bộ | so le | pha tối ưu | khe tham lam | tham lam so với so le |
|---|---|---|---|---|---|---|---|
| đứng | Nina | 0.25 | 0.350 [0.405] | 0.095 [0.126] | 0.080 [0.110] | **0.054** [0.071] | 1.75× |
| đứng | Nina | 0.1 | 0.492 [0.556] | 0.281 [0.339] | 0.207 [0.259] | **0.163** [0.208] | 1.72× |
| đứng | một bên | 0.25 | 0.345 [0.388] | 0.093 [0.122] | 0.081 [0.107] | **0.037** [0.052] | 2.52× |
| đứng | một bên | 0.1 | 0.470 [0.530] | 0.286 [0.343] | 0.250 [0.306] | **0.144** [0.185] | 1.99× |
| đứng | random_0 | 0.25 | 0.348 [0.386] | 0.082 [0.108] | 0.069 [0.093] | **0.041** [0.055] | 1.99× |
| đứng | random_0 | 0.1 | 0.467 [0.525] | 0.255 [0.312] | 0.216 [0.264] | **0.147** [0.191] | 1.73× |
| ngang | Nina | 0.25 | 0.192 [0.206] | 0.046 [0.054] | 0.034 [0.040] | **0.025** [0.031] | 1.87× |
| ngang | Nina | 0.1 | 0.335 [0.339] | 0.136 [0.151] | 0.104 [0.115] | **0.083** [0.097] | 1.64× |
| ngang | một bên | 0.25 | 0.148 [0.159] | 0.026 [0.029] | 0.021 [0.025] | **0.008** [0.010] | 3.2× |
| ngang | một bên | 0.1 | 0.251 [0.255] | 0.106 [0.115] | 0.080 [0.091] | **0.053** [0.059] | 2.0× |
| ngang | random_0 | 0.25 | 0.153 [0.167] | 0.026 [0.031] | 0.020 [0.025] | **0.011** [0.014] | 2.4× |
| ngang | random_0 | 0.1 | 0.247 [0.261] | 0.103 [0.118] | 0.084 [0.095] | **0.059** [0.071] | 1.74× |

Để đối chiếu, random Bernoulli ở Nina (test 1) cho 0.089 / 0.214 ở trục đứng và 0.038 / 0.103 ở trục ngang, với q = 0.25 / 0.1.

Đọc:
- **Thiết kế bằng r_cs đem lại thêm 1.6–3.2× so với lịch so le thông thường, 4–19× so với duty cycle đồng bộ, và tốt hơn cả random Bernoulli, ở cùng năng lượng.** Thứ tự r_cs (đồng bộ > so le > pha tối ưu > tham lam) khớp thứ tự NMSE thật ở **12/12 ô**. NMSE/r_cs = 0.75–0.99, tức r_cs bi quan nhẹ và nhất quán.
- **Lịch tối ưu rất lệch giữa các nút.** Tốc độ lấy mẫu dao động từ 0 đến 0.8; ví dụ với "một bên đông", trục đứng, q = 0.25, các nút sống có tốc độ [0.25, 0.19, 0.34, 0.22, 0.64, 0.34, 0.59, 0.42, 0, 0, 0, 0]. Bốn nút H10–H11 ở đầu cầu xa được cho **ngủ hẳn**, còn ngân sách dồn vào các nút cạnh nút mất. Đây là thông điệp thực tế dễ hiểu cho người vận hành.
- Đây là kết quả *mới* nhất của cả đợt thử: r_cs không còn là chỉ số "tự hiển nhiên" mà trở thành **công cụ thiết kế tiên nghiệm**, cần đúng một ma trận hiệp phương sai lành và không cần dữ liệu lúc vận hành. Liên hệ văn liệu: chọn cảm biến tham lam trong GP (Krause–Singh–Guestrin 2008, nhóm F); điểm mới là chọn theo *không gian × thời gian* cho nút không dây có ngân sách pin và khi đã mất cảm biến.
- Hạn chế cần làm thêm: (i) khe tham lam là từng mẫu riêng lẻ, nên chi phí đánh thức nút có thể lớn; cần bản ràng buộc theo cụm, mỗi nút một cụm với độ dài khác nhau. (ii) Lịch được tối ưu cho một mẫu mất đã biết; khi mẫu mất thay đổi thì phải tính lại, việc này rẻ (vài giây). (iii) Chưa thử trên HBTA.

## 6. Nhật ký chạy

- 02/10: smoke test (2 bản ghi) OK. Chạy Hardanger hai trục (13 bản ghi, 5 mẫu mất, 3 kiểu lấy mẫu × 3 q), khoảng 400 s cho mỗi mẫu mất mỗi trục. HBTA q = 0.5 và 0.25 chạy song song (khoảng 2.5–6 phút mỗi đoạn vì CPU bị chia).
- 02/10 (tối): HBTA chạy lại với nugget 1e-2 (lượt nugget 1e-6 bị dừng giữa chừng). Test 3 (thiết kế lịch) xong trong khoảng 75 s mỗi trục.

## 7. Bước 1: chọn nugget bằng cross-validation chỉ trên dữ liệu lành (`cv_nugget.py`, `verify_nugget.py`), XONG 02/10

Mục đích: nugget 1e-2 ở mục 3 được chọn trên một bản ghi *test* (DS1_SM_Z), nên có thiên lệch chọn tham số. Ở bước này nugget được chọn **chỉ trên dữ liệu lành**, sau đó kiểm chứng lại trên test.

Cách làm:
- Nugget là ν trong `Soo + ν·mean(diag J)·I`, định nghĩa như ở mục 2–3. Lưới ν: 1e-6, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1, 3e-1.
- Mỗi fold: tính hiệp phương sai trễ từ các bản ghi huấn luyện, dùng tổng theo từng bản ghi đã cache nên giống hệt `lagged_cov`. Trên bản ghi bị giữ lại, giả lập đúng các mẫu mất của test và mặt nạ random q. Cùng một phân rã trị riêng cho mỗi cửa sổ được dùng để chấm mọi ν.
- Điểm: NMSE gộp (tổng sai số bình phương / tổng năng lượng) của nút mất cho mỗi (fold, mẫu mất, q). ν được chọn là giá trị cực tiểu hoá trung bình log NMSE gộp.
- Hai kiểu fold:
  - `record` (lạc quan): HBTA giữ lại từng bản ghi (leave-one-record-out); Hardanger chia 5 fold ngẫu nhiên theo bản ghi.
  - `group` (trung thực, **dùng để chọn**): HBTA giữ lại cả một nhóm kích thích (P1_SM_Y, P1_SM_Z, P2_NM_Z, P2_SM_Y, P2_SM_Z), gồm cả hai lần lặp. Hardanger giữ lại cả một nguồn (LowWind, StormTor, StormRoar, normal_2014_09), mỗi nguồn chấm trên 10 bản ghi.
  - Lý do cần `group`: ở HBTA mỗi cấu hình được đo **hai lần**. Leave-one-record-out để bản lặp lại trong tập huấn luyện, nên chọn ν rất nhỏ (fold đầu tiên cho 1e-6 đến 3e-3). Như vậy là rò rỉ, không giống tình huống test, nơi kết cấu đã hư hại.
- Kiểm chứng (`verify_nugget.py`):
  - Hardanger: chấm gauss_joint trên 13 bản ghi bão với ν = 1e-6 và ν_CV trên cùng mặt nạ, rồi so với baseline công bằng của test 1.
  - HBTA: tái tạo **đúng** mặt nạ của `hbta_joint_test.py` (script tự kiểm tra rằng chạy lại với ν = 1e-2 cho đúng số đã lưu), rồi chấm với ν_CV và so với CS-DCT + FIR đã lưu.

### 7.1 Kết quả CV theo nhóm (XONG 02/10)

File: `feasibility/results/cv_nugget_{hardanger,hbta}_group.json`; tóm tắt ở `cv_summary_*_group.txt`; từng fold ở `cv_parts/`, log ở `cv_logs/`. Hai lượt CV theo bản ghi (`record`) bị dừng giữa chừng để dành CPU; log từng phần ở `log_cv_nugget_*_record_partial.txt`. Các fold đã chạy của lượt đó đều chọn ν nhỏ (1e-6 đến 3e-3), đúng như dự đoán về rò rỉ.

Trong bảng, "thiệt" của một fold là tỉ số giữa NMSE trung bình hình học khi dùng ν chung và khi dùng ν tốt nhất riêng của fold đó.

| Bộ dữ liệu, trục | Quy tắc | ν chọn | ν tốt nhất theo fold | Thiệt theo fold khi dùng ν chung |
|---|---|---|---|---|
| Hardanger ngang | cố định | 1e-3 | LowWind 3e-2; StormRoar 1e-6; StormTor 1e-6; normal 1e-3 | LowWind 1.14; bão 1.02–1.03 |
| Hardanger ngang | theo SNR | ν₀ = 1e-4 | LowWind 1e-4; StormRoar 1e-6; StormTor 1e-6; normal 1e-3 | ≤ 1.01 |
| Hardanger đứng | cố định | 1e-2 | LowWind 1e-1; bão và normal 1e-6 | LowWind 1.17; bão 1.06–1.07 |
| Hardanger đứng | theo SNR | ν₀ = 3e-4 | LowWind 3e-4; bão và normal 1e-6 | ≤ 1.02 |
| HBTA đứng | cố định | 3e-4 | P1_SM_Y 3e-4; P1_SM_Z 1e-3; P2_NM_Z 1e-3; P2_SM_Y 1e-3; P2_SM_Z 1e-6 | ≤ 1.04 |
| HBTA đứng | theo SNR | ν₀ = 1e-4 | 1e-6 đến 1e-2 | ≤ 1.07 |

NMSE trung bình hình học của quy tắc SNR so với quy tắc cố định (lấy giá trị tốt nhất của mỗi quy tắc): Hardanger ngang 0.994, đứng 0.953, HBTA 1.025.

Đọc:
- **Trên Hardanger, ν tối ưu phụ thuộc chế độ gió khi nugget cố định:** gió nhẹ cần 0.03–0.1, bão cần 1e-6. Lý do: hiệp phương sai lành bị năng lượng bão chi phối (vì nó là trung bình của y·yᵀ), nên với bản ghi gió nhẹ thì nhiễu cảm biến chiếm phần lớn hơn so với "mức prior".
- **Quy tắc theo SNR khử được sự phụ thuộc đó:** nó coi nhiễu cảm biến có mức tuyệt đối cố định và co giãn prior theo biên độ của cửa sổ. Với quy tắc này, **một ν₀ hợp cho mọi chế độ** (thiệt ≤ 2 %). Nó cũng là lựa chọn có cơ sở vật lý hơn, nên nên dùng trong bài.
- **Test Hardanger là bão (Ole, Urd), nên nugget nhỏ là đúng chế độ.** Kết quả test 1 dùng ν = 1e-6 vì vậy hợp lệ (xem kiểm chứng ở 7.2).
- **HBTA trên dữ liệu lành chọn ν nhỏ (3e-4 hoặc ν₀ = 1e-4), không phải 1e-2.** Trên dữ liệu lành, ν = 1e-2 kém hơn giá trị tốt nhất 23 %. Như vậy giá trị 1e-2 chọn trên bản ghi hư hại phản ánh **độ lệch do hư hại hoặc không dừng** mà dữ liệu lành không thấy được. Phải kiểm chứng xem với ν chọn trên dữ liệu lành, kết luận "Gauss liên hợp ≥ CS-DCT" có còn đứng không (mục 7.2).

### 7.2 Kiểm chứng trên test với ν chọn bằng CV (XONG)

**HBTA q = 0.25 (XONG).** Dùng đúng mặt nạ của mục 3.2. Kiểm tra tính đúng đắn: chạy lại với ν = 1e-2 khớp số đã lưu, lệch tối đa khoảng 4e-15. Bảng chỉ tính 8 đoạn có năng lượng; CS-DCT + FIR lấy từ lượt đã lưu. Trong mỗi ô, số trước là NMSE trung vị, phần trong ngoặc là "số đoạn GJ tốt hơn CS; CS/GJ trung vị".

| Mẫu | CS-DCT + FIR | GJ ν = 1e-2 (chọn trên test, mục 3.2) | GJ cố định ν = 3e-4 (CV lành) | GJ SNR ν₀ = 1e-4 (CV lành) |
|---|---|---|---|---|
| random_k18 | 0.083 | 0.075 (6/8; 1.09×) | 0.098 (3/8; 0.92×) | 0.099 (5/8; 1.03×) |
| blob_k18 | 0.688 | 0.223 (8/8; 2.18×) | 0.335 (7/8; 1.52×) | 0.364 (7/8; 1.61×) |
| side_wall | 0.172 | 0.068 (8/8; 1.74×) | 0.085 (7/8; 1.29×) | 0.096 (6/8; 1.31×) |
| deck_row | 0.087 | 0.072 (6/8; 1.05×) | 0.091 (2/8; 0.86×) | 0.086 (3/8; 0.91×) |
| **tổng GJ thắng** | | **28/32** | **19/32** | **21/32** |

So với ν = 1e-2, GJ với ν chọn trên dữ liệu lành kém hơn 1.14–1.52× (trung vị theo đoạn).

Đọc:
- **Với ν chọn trung thực (chỉ trên dữ liệu lành), Gauss liên hợp và CS-DCT gần như chia đôi trên HBTA** (19–21/32 ô). Kết quả phụ thuộc kiểu mất cảm biến:
  - **Mất theo cụm** (blob, cả tường bên): GJ tốt hơn **1.3–1.6×** (6–7/8 ô). Nút sống ở xa nên cần ngữ cảnh thời gian dài, và prior tương quan liên hợp làm tốt việc này.
  - **Mất rải rác** (ngẫu nhiên, hàng dầm): CS-DCT + FIR nhỉnh hơn **8–14 %**. Nút mất có hàng xóm sống ngay cạnh, nên chất lượng khôi phục chính các nút sống quyết định, và thưa theo tần số làm việc đó tốt hơn trên tín hiệu quét.
- **Con số 28/32 ở mục 3.2 có phần do chọn ν trên test** (bản ghi DS1_SM_Z). ν lớn bù cho độ lệch do hư hại và không dừng, điều mà dữ liệu lành không thấy. Khi viết bài phải dùng số chọn trung thực.
- **Quy tắc SNR không hợp với HBTA.** Ở những đoạn năng lượng rất cao và lệch mô hình mạnh (DS2_SM_Z giữa quét, E/E0 = 4.2), quy tắc này giảm ν đúng lúc cần tăng, nên thua CS ở cả 4 mẫu (ví dụ 0.38 so với 0.23). Trên HBTA, nugget đóng vai trò **độ lệch mô hình** chứ không phải nhiễu cảm biến.
- Hệ quả cho thông điệp bài: câu "thưa theo thời gian khi tín hiệu băng hẹp" **có một phần đúng**. Ở tín hiệu băng hẹp, khi nút mất nằm rải rác, CS-DCT nhỉnh hơn một chút. Nhưng ưu thế đó nhỏ (≤ 15 %, không phải 10–14×), và đảo chiều khi mất theo cụm. Đây là chỗ để thử **bộ lai**: CS-DCT điền nút sống, rồi Gauss liên hợp cho nút mất.

**HBTA q = 0.5 (XONG, chỉ chấm 8 đoạn có năng lượng; mặt nạ vẫn sinh đủ 15 đoạn đúng thứ tự).** Kiểm tra tính đúng đắn với ν = 1e-2 lệch ≤ 4e-16.

| Mẫu | CS-DCT + FIR | GJ ν = 1e-2 (chọn trên test) | GJ cố định ν = 3e-4 (CV lành) | GJ SNR ν₀ = 1e-4 (CV lành) |
|---|---|---|---|---|
| random_k18 | 0.049 | 0.054 | 0.060 (3/8; 0.98×) | 0.071 (3/8; 0.92×) |
| blob_k18 | 0.469 | 0.175 | 0.272 (6/8; 1.12×) | 0.500 (5/8; 1.07×) |
| side_wall | 0.087 | 0.044 | 0.051 (7/8; 1.32×) | 0.072 (6/8; 1.12×) |
| deck_row | 0.040 | 0.044 | 0.043 (1/8; 0.90×) | 0.045 (1/8; 0.86×) |
| **tổng GJ thắng** | | 20/32 | **17/32** | **15/32** |

**Hardanger (XONG, 13 bão, 45 ô mỗi trục, mặt nạ mới dùng chung cho mọi ν):**

| Trục | ν cố định (CV) | GJ cố định / GJ 1e-6, trung vị (khoảng) | ν₀ SNR (CV) | GJ SNR / GJ 1e-6 | GJ thắng baseline công bằng | Baseline tốt nhất / GJ, trung vị |
|---|---|---|---|---|---|---|
| ngang | 1e-3 | 1.02 (1.00–1.09) | 1e-4 | 1.00 (0.99–1.01) | 45/45 (cả ba ν) | 5.3× (1e-6) / 5.3× (cố định) / 5.3× (SNR) |
| đứng | 1e-2 | 1.06 (1.02–1.25) | 3e-4 | 1.02 (1.00–1.16) | 45/45 (cả ba ν) | 2.9× / 2.8× / 2.9× |

Đọc chung cho bước 1:
- **Hardanger: kết luận không đổi.** Với ν chọn trung thực, Gauss liên hợp vẫn thắng mọi baseline công bằng ở 90/90 ô, gấp khoảng 3–5×. Quy tắc SNR cho kết quả gần như trùng ν = 1e-6 trên bão, và hợp với *mọi* chế độ gió (mục 7.1), nên **đề xuất dùng quy tắc SNR cho kết cấu chịu tải môi trường** (gió, giao thông), nơi biên độ thay đổi nhiều bậc.
- **HBTA: kết luận đổi so với mục 3.2.** Với ν chọn trung thực, **Gauss liên hợp và CS-DCT ngang nhau** (q = 0.25: 19–21/32; q = 0.5: 15–17/32), và kết quả phụ thuộc kiểu mất cảm biến. Mất theo cụm hoặc cả tường bên: GJ tốt hơn 1.1–1.6×. Mất rải rác: CS-DCT nhỉnh hơn 2–14 %. Trên HBTA, quy tắc cố định (3e-4) tốt hơn quy tắc SNR, vì sai số do lệch mô hình chứ không do nhiễu.
- **Không có một quy tắc nugget nào tốt cho cả hai kết cấu.** Cách trung thực là chọn ν bằng CV theo nhóm điều kiện trên dữ liệu lành của chính kết cấu đó. Đây là một bước trong quy trình, cần ghi rõ trong bài.
- **Thông điệp bài cập nhật:** tín hiệu rộng băng thì ghép không gian × thời gian thắng rõ (3–5×). Tín hiệu băng hẹp không dừng thì hai prior ngang nhau: thưa theo tần số lợi khi nút mất rải rác, tương quan liên hợp lợi khi mất theo cụm. Đây là phiên bản trung thực, nhẹ hơn của câu "thưa theo thời gian khi băng hẹp" ban đầu, và mở đường cho **bộ lai** (CS-DCT điền nút sống rồi Gauss liên hợp cho nút mất).
- Lưu ý tái lập: mặt nạ ở test 1 được sinh bằng `hash()` của Python, vốn bị ngẫu nhiên hoá mỗi lần chạy, nên **không tái lập chính xác được**. Mọi script từ bước 1 trở đi dùng `zlib.crc32` (tái lập được). Mặt nạ của HBTA (`default_rng(int(q*1000))`) vẫn tái lập được.

## 8. Bộ lai CS-DCT + Gauss liên hợp trên HBTA (`hybrid_hbta.py`), XONG 02/10

Động lực (mục 7.2): với nugget chọn trung thực, CS-DCT khôi phục *nút sống* tốt hơn, nên thắng khi nút mất nằm rải rác; Gauss liên hợp có ngữ cảnh thời gian dài, nên thắng khi mất theo cụm. Bộ lai thử lấy cả hai.

Cách làm, giữ đúng mặt nạ của mục 3.2 (tái tạo từ `default_rng(int(q*1000))`):
1. **CS-DCT điền nút sống:** OMP, cửa sổ 512, tối đa 32 atom, y hệt lượt đã lưu. `Yfill` giữ giá trị thật ở mẫu quan sát và chỉ dùng CS ở mẫu thiếu.
2. **Tự kiểm định CS, không cần nhãn:** với mỗi nút sống và mỗi cửa sổ 512, giấu 10 % số mẫu *quan sát được*, chạy lại OMP trên phần còn lại, rồi đo sai số trên phần giấu, được phương sai sai số ε_a của nút đó. Bước này chỉ dùng dữ liệu có lúc vận hành, không dùng gì từ nút mất và không chỉnh tham số trên test.
3. **Các phương pháp**, đều chấm trên cùng đoạn [32, T − 32) ở nút mất:
   - `cs_fir8`: đầu ra OMP ở mọi mẫu, rồi FIR L = 8. Đây là phương pháp CS-DCT + FIR đã lưu, dùng để kiểm tra tính đúng đắn.
   - `cs_fir8_fill`: như trên nhưng dùng `Yfill`.
   - `cs_fir8_nz`: `Yfill`, FIR thiết kế có nhiễu đầu vào (1 − q)·ε_a.
   - `cs_fir32`, `cs_fir32_nz`: như hai dòng trên nhưng FIR L = 32 (ngữ cảnh ±32 mẫu).
   - `gj`: Gauss liên hợp chỉ trên mẫu quan sát, ν = 3e-4 (giá trị CV ở mục 7).
   - **`hybrid`**: Gauss liên hợp trên **mọi** mẫu của nút sống, nhiễu không đồng nhất. Mẫu thật có nugget 3e-4·s; mẫu do CS điền có 3e-4·s + ε_a. Cửa sổ 64, trượt bước 32.
4. Chấm 8 đoạn có năng lượng (E/E0 ≥ 0.05) × q ∈ {0.25, 0.5}. Mỗi (q, đoạn) là một tiến trình riêng; kết quả nằm ở `results/hybrid_parts/`, log ở `results/hybrid_logs/`, tổng hợp ở `results/hybrid_summary.md` và `hybrid_summary.json`.

### 8.1 Kết quả (XONG)

Kiểm tra tính đúng đắn: `cs_fir8` khớp CS-DCT + FIR đã lưu, lệch ≤ 4e-13 (q = 0.25: 3.7e-13; q = 0.5: 2.3e-13), tức mặt nạ và CS được tái tạo đúng. Sai số CS tự kiểm định (ε/var, trung vị) là 0.105 ở q = 0.25 so với sai số thật 0.072 (bi quan khoảng 1.5×), và 0.018 ở q = 0.5 so với 0.017 (gần đúng).

NMSE trung vị ở nút mất, 8 đoạn có năng lượng, chấm trên [32, T − 32):

| q | Mẫu | cs_fir8 (cũ) | cs_fir8_fill | cs_fir8_nz | cs_fir32 | **cs_fir32_nz** | gj (3e-4) | **hybrid** | hybrid thắng CS8 / GJ |
|---|---|---|---|---|---|---|---|---|---|
| 0.25 | random_k18 | 0.083 | 0.082 | 0.065 | 0.068 | **0.064** | 0.097 | 0.072 | 6/8, 8/8 |
| 0.25 | blob_k18 | 0.688 | 0.684 | 0.196 | 0.327 | **0.161** | 0.335 | 0.255 | 7/8, 8/8 |
| 0.25 | side_wall | 0.172 | 0.171 | 0.066 | 0.077 | **0.056** | 0.084 | 0.064 | 7/8, 8/8 |
| 0.25 | deck_row | 0.087 | 0.087 | 0.060 | 0.064 | 0.056 | 0.091 | **0.054** | 6/8, 8/8 |
| 0.5 | random_k18 | 0.049 | 0.047 | **0.045** | 0.047 | 0.048 | 0.060 | 0.054 | 6/8, 8/8 |
| 0.5 | blob_k18 | 0.469 | 0.472 | 0.157 | 0.171 | **0.141** | 0.272 | 0.243 | 6/8, 8/8 |
| 0.5 | side_wall | 0.088 | 0.083 | 0.044 | 0.040 | **0.038** | 0.051 | 0.046 | 7/8, 8/8 |
| 0.5 | deck_row | 0.040 | 0.039 | 0.038 | 0.036 | **0.036** | 0.043 | 0.037 | 5/8, 8/8 |

Đọc:
- **Bộ lai Gauss liên hợp (nhiễu không đồng nhất) thắng Gauss liên hợp thuần ở 64/64 cặp (đoạn, mẫu)** (1.08–1.29× theo trung vị) và thắng CS-DCT + FIR8 ở 50/64. Như vậy việc dùng CS để điền nút sống rồi đưa sai số CS vào mô hình là có ích.
- **Tốt nhất gần như mọi ô lại là bản rẻ `cs_fir32_nz`:** CS điền nút sống, rồi FIR ±32 trễ thiết kế với nhiễu đầu vào (1 − q)·ε_a. Nó tốt hơn CS-DCT + FIR8 cũ **1.0–4.3×** (rõ nhất khi mất theo cụm: 0.69 → 0.16) và tốt hơn Gauss liên hợp **1.2–2.1×**. Nó không cần giải hệ lớn theo từng cửa sổ: chỉ một lần thiết kế FIR cho mỗi mẫu mất.
- **Hai thành phần đều đóng góp.** Thay giá trị OMP bằng giá trị thật ở mẫu quan sát (`fill`) gần như không đổi gì. **Mô hình nhiễu (`_nz`) đóng góp lớn nhất**, khi mất theo cụm tới 3.5×. Ngữ cảnh dài (L = 32) thêm một ít.
- **Cần làm rõ cơ chế** (mục 8.2): ε_a lớn (2–25 % phương sai), nên số hạng nhiễu đầu vào cũng là một ridge lớn. Trên bản ghi hư hại, FIR học từ dữ liệu lành có thể "quá tự tin", và ridge lớn có thể có lợi tự thân. Ablation dưới đây tách hai hiệu ứng.

### 8.2 Ablation: mô hình sai số CS hay chỉ là điều chuẩn? (`ridge_ablation_hbta.py`, XONG)

Chỉ dùng FIR L = 8. Ridge ρ được cộng vào đường chéo, đo theo tỉ lệ với phương sai prior trung bình; ρ = 0 là thiết kế mặc định cũ. Hai loại đầu vào: (a) **đủ dữ liệu** (100 % mẫu của nút sống, không lấy mẫu một phần); (b) **CS điền**. ρ cũng được chọn bằng CV theo nhóm trên dữ liệu lành; kết quả là **ρ = 0**: trên dữ liệu lành, ρ = 0.01 kém 1.36× và ρ = 0.1 kém 2.27×. File: `ridge_cv_hbta.json`, `ridge_ablation_summary.md`, `ridge_parts/`.

NMSE trung vị trên 8 đoạn có năng lượng. Cột "nz" là thiết kế có mô hình nhiễu (1 − q)·ε_a, trong ngoặc là ρ tương đương (trung bình):

| q | Mẫu | Đủ dữ liệu ρ = 0 | Đủ dữ liệu, ρ tốt nhất | CS điền ρ = 0 | CS điền, ρ tốt nhất | **CS điền, nz** |
|---|---|---|---|---|---|---|
| 0.25 | random_k18 | 0.043 | 0.042 (0.003–0.03) | 0.082 | 0.064 (0.03) | 0.065 (0.070) |
| 0.25 | blob_k18 | 0.447 | 0.165 (0.03) | 0.684 | 0.208 (0.03) | **0.196** (0.082) |
| 0.25 | side_wall | 0.073 | 0.043 (0.01) | 0.171 | 0.072 (0.03) | **0.066** (0.074) |
| 0.25 | deck_row | 0.032 | 0.032 (0–0.003) | 0.087 | 0.058 (0.03–0.1) | 0.060 (0.062) |
| 0.5 | random_k18 | 0.043 | 0.042 | 0.047 | 0.044 (0.003–0.01) | 0.045 (0.008) |
| 0.5 | blob_k18 | 0.447 | 0.165 (0.03) | 0.472 | 0.170 (0.03) | **0.157** (0.011) |
| 0.5 | side_wall | 0.073 | 0.043 (0.01) | 0.083 | 0.048 (0.01) | **0.044** (0.010) |
| 0.5 | deck_row | 0.032 | 0.032 | 0.039 | 0.037 (0.003–0.01) | 0.038 (0.009) |

Đọc:
- **Phần lớn lợi ích của `_nz` khi mất theo cụm là do điều chuẩn trước độ lệch do hư hại.** Chính FIR *đủ dữ liệu* cũng tốt lên 2.7× (cụm) và 1.7× (tường bên) khi tăng ρ tới khoảng 0.01–0.03. CV trên dữ liệu lành chọn ρ = 0 nên không thấy được điều này; cùng hiện tượng với nugget ở mục 7. Với mất rải rác (ngẫu nhiên, hàng dầm), ridge gần như không ảnh hưởng.
- **Thiết kế có mô hình nhiễu tự đạt mức điều chuẩn gần tối ưu mà không cần nhãn.** Ở q = 0.25 nó ngang ρ tốt nhất trên lưới (ρ tốt nhất đó chỉ chọn được nếu biết đáp án). Ở q = 0.5, nhờ trọng số theo từng nút, nó **tốt hơn mọi ridge đồng nhất** (0.157 so với 0.170; 0.044 so với 0.048), và tốt hơn cả FIR đủ dữ liệu với ridge tốt nhất (0.165 với mất theo cụm). Vậy mô hình sai số CS có phần đóng góp riêng, nhưng nhỏ hơn phần điều chuẩn.
- **Hệ quả cho mọi so sánh trước đó trên HBTA:** cả FIR lẫn Gauss liên hợp học từ dữ liệu lành đều thiếu điều chuẩn khi áp lên bản ghi hư hại, và mức điều chuẩn "đúng" không chọn được từ dữ liệu lành. Đây là một giới hạn cơ bản cần nói trong bài. Nó cũng là manh mối cho bài VS5 (tỉ số sai số thực / dự đoán làm dấu hiệu hư hại).
- Cần kiểm tra thêm: trên bản ghi **lành** (không có độ lệch do hư hại), thiết kế `_nz` có làm hại không (mục 8.3).

### 8.3 Kiểm tra trên bản ghi LÀNH (`healthy_check_hbta.py`, XONG)

Thiết lập: 10 bản ghi UDS, mỗi bản ghi lấy đoạn giữa dài 8192 mẫu. Hiệp phương sai được tính từ các nhóm kích thích *khác* (leave-one-excitation-group-out), cùng 4 mẫu mất, mặt nạ random (seed `zlib.crc32`), CS điền và tự kiểm định như mục 8. Chỉ chạy các biến thể FIR (Gauss liên hợp và bộ lai tốn kém nên chưa chạy). File: `healthy_parts/`, `healthy_check_summary.md`.

NMSE trung vị, tách theo kiểu kích thích (SM = quét sine, 8 bản ghi; NM = nhiễu rộng băng, 2 bản ghi):

| q | Kích thích | Mẫu | FIR đủ dữ liệu | FIR đủ dữ liệu ρ = 0.03 | CS điền + FIR8 | CS điền + FIR8 nz | CS điền + FIR32 | CS điền + FIR32 nz |
|---|---|---|---|---|---|---|---|---|
| 0.25 | SM | random_k18 | 0.032 | 0.071 | 0.071 | 0.122 | **0.063** | 0.145 |
| 0.25 | SM | blob_k18 | 0.313 | 0.307 | 0.569 | 0.288 | 0.411 | **0.268** |
| 0.25 | SM | side_wall | 0.172 | 0.203 | 0.293 | 0.246 | **0.232** | 0.269 |
| 0.25 | SM | deck_row | 0.023 | 0.053 | 0.068 | 0.112 | **0.056** | 0.145 |
| 0.25 | NM | random_k18 | **0.007** | 0.009 | 0.934 | 0.369 | 0.625 | 0.352 |
| 0.25 | NM | blob_k18 | **0.013** | 0.016 | 2.386 | 0.351 | 1.225 | 0.337 |
| 0.25 | NM | side_wall | **0.022** | 0.026 | 2.034 | 0.488 | 1.081 | 0.454 |
| 0.25 | NM | deck_row | **0.002** | 0.004 | 0.848 | 0.336 | 0.564 | 0.324 |
| 0.5 | SM | random_k18 | 0.032 | 0.071 | **0.037** | 0.059 | 0.043 | 0.082 |
| 0.5 | SM | blob_k18 | 0.313 | 0.307 | 0.339 | 0.266 | 0.275 | **0.245** |
| 0.5 | SM | deck_row | 0.023 | 0.053 | **0.028** | 0.056 | 0.035 | 0.083 |
| 0.5 | NM | random_k18 | **0.007** | 0.009 | 0.261 | 0.114 | 0.169 | 0.100 |

Đọc:
- **Trên bản ghi lành, mô hình nhiễu làm hại khi mất rải rác** (ngẫu nhiên, hàng dầm: kém **1.6–2.6×**), nhưng vẫn giúp khi mất theo cụm. Ngay cả trên dữ liệu lành, mất theo cụm cũng chịu độ lệch giữa các nhóm kích thích. Vậy thiết kế `_nz` **không phải lợi miễn phí**: nó là một núm vặn đổi độ chính xác lúc lành lấy độ bền khi có độ lệch (do hư hại hoặc điều kiện kích thích khác). Trên bản ghi hư hại nó tốt hơn 1.3–4×; trên bản ghi lành với mất rải rác nó kém khoảng 2×. Không chọn được mức tối ưu nếu không biết trước có độ lệch hay không.
- **Phát hiện phụ có giá trị cho thông điệp bài:** cùng cây cầu HBTA, khi kích thích là **nhiễu rộng băng (NM)**, CS-DCT **hỏng hẳn** (NMSE 0.85–2.4 ở q = 0.25), trong khi FIR đủ dữ liệu chỉ 0.002–0.02. Khi kích thích là **quét sine (SM)** thì CS dùng được. Đây chính là phép tương phản "rộng băng ↔ băng hẹp" mà PAPER_CONCEPT định tìm bằng một kết cấu thứ ba, nhưng nó có sẵn **trong cùng một kết cấu**, chỉ khác kiểu kích thích. Tập test hư hại còn có các bản ghi `P2_DS*_NM_Z`, chưa dùng tới.

### 8.4 Kết luận mục 8 (bộ lai)

1. **Bộ lai Gauss liên hợp + CS điền (nhiễu không đồng nhất) tốt hơn Gauss liên hợp thuần ở 64/64 cặp** trên bản ghi hư hại (1.08–1.29×). Nó là cách ghép hai prior có cơ sở nhất, nhưng không phải phương pháp tốt nhất.
2. **Biến thể tốt nhất trên bản ghi hư hại là CS điền + FIR32 có mô hình nhiễu** (tốt hơn CS-DCT cũ 1.0–4.3×, tốt hơn Gauss liên hợp 1.2–2.1×). Nhưng ablation (8.2) và bản ghi lành (8.3) cho thấy phần lớn lợi ích là **điều chuẩn trước độ lệch do hư hại**. Trên bản ghi lành với mất rải rác, nó kém khoảng 2×.
3. **Vấn đề gốc trên HBTA là độ lệch phân bố (hư hại, điều kiện kích thích), không phải chọn prior.** Mọi bộ ước lượng học từ dữ liệu lành (FIR, Gauss liên hợp, bộ lai) đều cần mức điều chuẩn mà dữ liệu lành không chọn được. Bài phải nói rõ giới hạn này; có thể nối sang VS5, dùng tỉ số sai số thực/dự đoán để phát hiện độ lệch và tăng điều chuẩn khi cần.
4. **Đề xuất cho bài:** dùng phép tương phản NM ↔ SM trên HBTA làm trục "rộng băng ↔ băng hẹp" (thay cho việc thêm kết cấu thứ ba). Bước tiếp theo nên là: Gauss liên hợp và CS-DCT trên các bản ghi hư hại NM so với SM, cùng mẫu mất, nugget chọn bằng CV.

## 9. Rộng băng và băng hẹp trên CÙNG kết cấu và cùng trạng thái hư hại: HBTA NM so với SM (`nmsm_hbta.py`), XONG 02/10

Ý tưởng: mục 8.3 cho thấy trên bản ghi lành của HBTA, CS-DCT hỏng hẳn khi kích thích là nhiễu (NM) nhưng dùng được khi kích thích là quét sine (SM). Nếu điều đó cũng đúng trên bản ghi hư hại thì bài có được trục "rộng băng ↔ băng hẹp" ngay trong một kết cấu, thay cho mục 2 của danh sách việc cũ (thêm Route 345 hoặc LUMO).

Thiết lập:
- **Cặp bản ghi:** `MVS_P2_DS{k}_NM_Z_01` và `MVS_P2_DS{k}_SM_Z_01`, k = 1…8. Cùng trạng thái hư hại, cùng vị trí máy kích P2, cùng phương Z; **chỉ khác kiểu kích thích**.
- **Đoạn chấm:** đoạn giữa dài 8192 mẫu của mỗi bản ghi. Mặt nạ random với q ∈ {0.25, 0.5}, seed `zlib.crc32`. Cùng 4 mẫu mất; hiệp phương sai lành từ 10 bản ghi UDS.
- **Các phương pháp** (chấm trên [32, T − 32)): `full_fir8` (FIR với đủ dữ liệu, làm mốc), `cs_fir8` (CS-DCT + FIR cũ), `cs_fir8_fill`, `cs_fir32_nz` (biến thể tốt nhất của mục 8), `gj_3e-4` (Gauss liên hợp, nugget chọn bằng CV), `gj_1e-2` (để xem độ nhạy).
- File: `hbta_nmsm_segments.npz` (cache), `nmsm_parts/`, `nmsm_logs/`, `nmsm_summary.md`, `nmsm_summary.json`.

### 9.1 Kết quả (XONG, 32 tiến trình, không lỗi)

Bảng đầy đủ: `results/nmsm_summary.md`. Đoạn giữa của bản ghi có E/E0 trung vị 0.30 với NM và 1.68 với SM. Sai số CS khi khôi phục nút sống (chia cho phương sai, trung vị): **NM 1.47 (q = 0.25) và 0.57 (q = 0.5); SM 0.059 và 0.012.**

NMSE trung vị ở nút mất trên 8 trạng thái hư hại. Hai cột cuối là tỉ số trung vị theo bản ghi; trong ngoặc là số bản ghi mà GJ tốt hơn.

| q | Kích thích | Mẫu | FIR đủ dữ liệu | CS-DCT + FIR8 | CS điền + FIR8 | CS điền + FIR32 nz | **GJ 3e-4** | GJ 1e-2 | CS8 / GJ | CS32nz / GJ |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.25 | NM | random_k18 | 0.014 | 0.975 | 0.959 | 0.357 | **0.022** | 0.022 | 46× (8/8) | 16.6× (8/8) |
| 0.25 | NM | blob_k18 | 0.023 | 2.361 | 2.337 | 0.342 | **0.032** | 0.033 | 80× (8/8) | 11.3× (7/8) |
| 0.25 | NM | side_wall | 0.043 | 2.105 | 2.088 | 0.452 | **0.056** | 0.056 | 42× (8/8) | 9.2× (8/8) |
| 0.25 | NM | deck_row | 0.003 | 0.916 | 0.899 | 0.334 | **0.009** | 0.009 | 109× (8/8) | 38× (8/8) |
| 0.25 | SM | random_k18 | 0.006 | 0.059 | 0.057 | 0.024 | **0.016** | 0.018 | 3.5× (6/8) | 1.53× (5/8) |
| 0.25 | SM | blob_k18 | 0.026 | 0.280 | 0.276 | 0.046 | **0.040** | 0.041 | 5.1× (7/8) | 1.06× (5/8) |
| 0.25 | SM | side_wall | 0.025 | 0.270 | 0.267 | 0.071 | **0.053** | 0.058 | 4.4× (7/8) | 1.34× (5/8) |
| 0.25 | SM | deck_row | 0.003 | 0.056 | 0.054 | 0.019 | **0.010** | 0.011 | 4.1× (6/8) | 1.88× (7/8) |
| 0.5 | NM | random_k18 | 0.014 | 0.369 | 0.268 | 0.108 | **0.016** | 0.018 | 25× (8/8) | 7.2× (8/8) |
| 0.5 | NM | blob_k18 | 0.023 | 0.849 | 0.707 | 0.116 | **0.025** | 0.028 | 34× (8/8) | 4.5× (6/8) |
| 0.5 | NM | side_wall | 0.043 | 0.758 | 0.620 | 0.168 | 0.045 | **0.042** | 19× (8/8) | 4.8× (8/8) |
| 0.5 | NM | deck_row | 0.003 | 0.350 | 0.246 | 0.089 | **0.004** | 0.006 | 83× (8/8) | 21× (8/8) |
| 0.5 | SM | random_k18 | 0.006 | 0.015 | 0.011 | 0.010 | **0.008** | 0.011 | 1.8× (5/8) | 1.19× (5/8) |
| 0.5 | SM | blob_k18 | 0.026 | 0.054 | 0.046 | 0.031 | 0.031 | 0.033 | 1.5× (7/8) | 0.91× (2/8) |
| 0.5 | SM | side_wall | 0.025 | 0.053 | 0.045 | 0.038 | **0.030** | 0.041 | 1.7× (8/8) | 1.24× (5/8) |
| 0.5 | SM | deck_row | 0.003 | 0.012 | 0.008 | 0.007 | **0.005** | 0.007 | 2.2× (6/8) | 1.45× (7/8) |

Đọc:
- **Cùng cây cầu, cùng trạng thái hư hại, cùng vị trí máy kích, chỉ đổi kiểu kích thích:**
  - **NM (nhiễu rộng băng):** CS hỏng hẳn. Khôi phục nút sống sai 57–147 % phương sai; CS-DCT + FIR có NMSE 0.35–2.4, tức tệ hơn đoán bằng 0. Gauss liên hợp tốt hơn **19–109×** (8/8 bản ghi ở mọi ô) và tốt hơn cả biến thể CS tốt nhất 4–38×.
  - **SM (quét sine):** CS dùng được (sai số nút sống 1–6 %), nhưng Gauss liên hợp vẫn **bằng hoặc tốt hơn** biến thể CS tốt nhất (0.9–1.9×), và tốt hơn CS-DCT + FIR cũ 1.5–5×.
- **Gauss liên hợp bám sát mốc FIR đủ dữ liệu ở cả hai kiểu kích thích:** chỉ kém 1.05–1.5× ở q = 0.5 và 1.3–3× ở q = 0.25. Như vậy, với kích thích rộng băng, giữ 50 % mẫu gần như không mất gì.
- **Nugget không nhạy ở đây:** 3e-4 và 1e-2 cho kết quả gần nhau. Bộ bản ghi P2_SM_Z khớp cấu hình huấn luyện tốt hơn bộ P1 ở mục 3, 7 và 8, nên ít lệch hơn.
- **So với mục 7.2 và 8** (bản ghi P1, quét theo phương Y và Z): ở đó Gauss liên hợp và CS hoà nhau. Ở đây (P2_SM_Z) Gauss nhỉnh hơn. Gộp lại, **trên tín hiệu băng hẹp, CS chưa bao giờ thắng rõ** (tốt nhất là hoà, hoặc nhỉnh hơn ≤ 15 % khi mất rải rác); **trên tín hiệu rộng băng, CS thua 1–2 bậc độ lớn**, cả ở Hardanger lẫn HBTA NM.

### 9.2 Hệ quả cho bài

Thông điệp có thể viết (thay cho thông điệp cũ trong PAPER_CONCEPT):

> *Với nút không dây vừa chết vừa chỉ ghi một phần thời gian, prior tương quan không gian × thời gian học từ dữ liệu lành là lựa chọn an toàn. Nó thắng 1–2 bậc độ lớn khi kích thích rộng băng (gió ở Hardanger; máy kích nhiễu ở HBTA), và hoà hoặc thắng khi kích thích băng hẹp (quét sine ở HBTA). Prior thưa theo tần số chỉ cạnh tranh được khi tín hiệu băng hẹp và chưa bao giờ thắng rõ. Cùng phép tính Gauss cho ra r_cs, và r_cs thiết kế được lịch bật/tắt theo ngân sách pin.*

Điểm mạnh của trục NM ↔ SM: nó **cô lập đúng một biến** (dải tần của kích thích), trong khi so Hardanger với HBTA thì khác cả kết cấu, tần số lấy mẫu, cảm biến và môi trường. Có thể thay việc thêm kết cấu thứ ba bằng trục này.

## 10. Thiết kế lịch có ràng buộc theo cụm (`burst_design.py`), XONG 03/10

Vấn đề của mục 5b: lịch khe tham lam (tốt nhất) đánh thức nút rất nhiều lần mỗi chu kỳ, khoảng 60–130 lần cho 12 nút. Trên phần cứng không dây, mỗi lần đánh thức tốn năng lượng (khởi động ADC, đồng bộ đồng hồ), nên lịch đó khó dùng thật.

Ràng buộc mới: **mỗi nút sống bật tối đa một cụm liên tục mỗi chu kỳ** (chu kỳ = cửa sổ = 64 mẫu; cụm có thể vòng qua ranh giới chu kỳ). Độ dài m_a ≥ 0 và pha của cụm được phép khác nhau giữa các nút; tổng số mẫu bằng ngân sách round(q·64)·|A|.

Các lịch so sánh ở cùng ngân sách:
- `burst_sync`: độ dài đều, cùng pha.
- `burst_stag`: độ dài đều, pha ngẫu nhiên (trung vị của 5 lần rút).
- `burst_opt`: độ dài đều, pha chọn bằng coordinate descent trên r_cs (như mục 5b).
- **`burst_greedy` (mới):** tham lam giảm tr(phương sai hậu nghiệm của nút mất) dưới ràng buộc một cụm. Mỗi bước có hai loại nước đi: mở cụm mới cho một nút chưa bật (ở bất kỳ pha nào), hoặc kéo dài cụm hiện có thêm 1 mẫu ở đầu hoặc cuối; cập nhật hạng 1. Sau đó chạy 1 vòng coordinate descent trên pha. `burst_greedy_raw` là bản chưa tinh chỉnh pha.
- `slots_greedy`: khe tự do, không ràng buộc (tham chiếu).

Mỗi lịch báo NMSE thật, r_cs và **số lần đánh thức mỗi chu kỳ**, tức tổng số đoạn liên tục (vòng) của mọi nút.

Dữ liệu:
- **Hardanger:** 26 bản ghi bão mù; 3 mẫu mất (Nina, một bên đông, random_0); q ∈ {0.25, 0.1}; nugget 1e-6, như mục 5b nên so sánh trực tiếp được.
- **HBTA (mới cho phần thiết kế):** hiệp phương sai từ 10 bản ghi UDS, nugget 3e-4 (CV). NMSE thật trên 16 đoạn hư hại P2 của mục 9, báo riêng cho 8 bản ghi NM và 8 bản ghi SM. 4 mẫu mất; q ∈ {0.25, 0.1}.
- File: `burst_parts/`, `burst_logs/`, `burst_design_summary.md`.

### 10.1 Kết quả (XONG). Bảng đầy đủ: `results/burst_design_summary.md`

Kiểm tra tính đúng đắn: số của `burst_sync` và `burst_stag` trên Hardanger trùng đúng mục 5b (ví dụ Nina, trục đứng, q = 0.25: 0.3503 / 0.0947).

**Hardanger** (NMSE thật trên 26 bão; số lần đánh thức mỗi chu kỳ trong ngoặc):

| Trục | Mẫu, q | đồng bộ | so le | pha tối ưu | **cụm tham lam** | khe tự do | cụm / so le |
|---|---|---|---|---|---|---|---|
| ngang | Nina 0.25 | 0.192 (12) | 0.046 (12) | 0.034 (12) | **0.032 (12)** | 0.025 (131) | 1.43× |
| ngang | Nina 0.1 | 0.335 (12) | 0.136 (12) | 0.107 (12) | **0.107 (12)** | 0.083 (64) | 1.27× |
| ngang | một bên 0.25 | 0.148 (12) | 0.026 (12) | 0.021 (12) | **0.011 (11)** | 0.008 (126) | 2.36× |
| ngang | một bên 0.1 | 0.251 (12) | 0.106 (12) | 0.082 (12) | **0.071 (10)** | 0.053 (65) | 1.49× |
| ngang | random_0 0.25 | 0.153 (12) | 0.026 (12) | 0.021 (12) | **0.019 (12)** | 0.011 (130) | 1.40× |
| ngang | random_0 0.1 | 0.247 (12) | 0.103 (12) | 0.083 (12) | **0.083 (12)** | 0.059 (64) | 1.23× |
| đứng | Nina 0.25 | 0.350 (12) | 0.095 (12) | 0.080 (12) | **0.068 (10)** | 0.054 (117) | 1.40× |
| đứng | Nina 0.1 | 0.492 (12) | 0.281 (12) | 0.209 (12) | **0.206 (10)** | 0.163 (66) | 1.37× |
| đứng | một bên 0.25 | 0.345 (12) | 0.093 (12) | 0.080 (12) | **0.052 (8)** | 0.037 (118) | 1.79× |
| đứng | một bên 0.1 | 0.470 (12) | 0.286 (12) | 0.251 (12) | **0.204 (8)** | 0.144 (63) | 1.40× |
| đứng | random_0 0.25 | 0.348 (12) | 0.082 (12) | 0.071 (12) | **0.059 (10)** | 0.041 (122) | 1.37× |
| đứng | random_0 0.1 | 0.467 (12) | 0.255 (12) | 0.216 (12) | **0.190 (10)** | 0.147 (63) | 1.34× |

**HBTA** (NMSE thật trên 8 bản ghi hư hại NM / 8 bản ghi hư hại SM; số lần đánh thức trong ngoặc):

| Mẫu, q | đồng bộ | so le | pha tối ưu | **cụm tham lam** | khe tự do | cụm / so le (NM / SM) |
|---|---|---|---|---|---|---|
| random_k18 0.25 | 0.57 / 0.67 (40) | 0.027 / 0.025 (40) | 0.024 / 0.020 | **0.020 / 0.016 (40)** | 0.017 / 0.011 (291) | 1.33× / 1.53× |
| random_k18 0.1 | 0.73 / 0.83 (40) | 0.062 / 0.075 | 0.049 / 0.057 | **0.045 / 0.051 (40)** | 0.035 / 0.038 (189) | 1.37× / 1.47× |
| blob_k18 0.25 | 0.56 / 0.68 (40) | 0.037 / 0.047 | 0.036 / 0.048 | **0.031 / 0.042 (40)** | 0.029 / 0.038 (300) | 1.19× / 1.12× |
| blob_k18 0.1 | 0.73 / 0.84 (40) | 0.063 / 0.092 | 0.054 / 0.076 | **0.043 / 0.057 (35)** | 0.040 / 0.043 (129) | 1.45× / 1.60× |
| side_wall 0.25 | 0.56 / 0.75 (49) | 0.062 / 0.069 | 0.058 / 0.058 | **0.053 / 0.044 (49)** | 0.048 / 0.033 (338) | 1.16× / 1.57× |
| side_wall 0.1 | 0.73 / 0.94 (49) | 0.106 / 0.155 | 0.090 / 0.118 | **0.087 / 0.122 (48)** | 0.071 / 0.083 (198) | 1.22× / 1.27× |
| deck_row 0.25 | 0.57 / 0.67 (48) | 0.012 / 0.016 | 0.010 / 0.012 | **0.007 / 0.009 (48)** | 0.006 / 0.007 (247) | 1.65× / 1.68× |
| deck_row 0.1 | 0.74 / 0.83 (48) | 0.035 / 0.044 | 0.026 / 0.034 | **0.022 / 0.029 (48)** | 0.015 / 0.018 (184) | 1.59× / 1.55× |

Tổng hợp:

| | Hardanger (12 ô) | HBTA NM (8 ô) | HBTA SM (8 ô) |
|---|---|---|---|
| Cụm tham lam so với so le (trung vị, khoảng) | **1.40× (1.23–2.36)** | **1.35× (1.16–1.65)** | **1.54× (1.12–1.68)** |
| Cụm tham lam so với pha tối ưu, độ dài đều | 1.15× (0.99–1.94); bằng hoặc tốt hơn ở 10/12 ô | 1.16× (1.03–1.31); 8/8 | 1.21× (0.97–1.33); 7/8 |
| Cụm tham lam so với đồng bộ | 4.3× (2.3–13.8) | **17× (8–78)** | **17× (8–71)** |
| Khe tự do so với cụm tham lam (cái giá của ràng buộc) | khe tự do tốt hơn 1.25–1.70×, nhưng cần đánh thức nhiều hơn **9.4× (5–15×)** | đánh thức nhiều hơn 4.9× (3.7–7.5×) | như NM |
| Thứ tự r_cs khớp NMSE thật (cặp lịch) | **119/120** | **80/80** | **78/80** |

Đọc:
- **Thiết kế theo cụm bằng r_cs dùng được trên phần cứng thật:** tốt hơn lịch so le thông thường **1.35–1.54× (trung vị)**, mà số lần đánh thức bằng hoặc **ít hơn** (một số nút được cho ngủ hẳn, ví dụ "một bên đông" chỉ còn 8/12 nút). Mức lợi lớn nhất (2.4×) đến khi mẫu mất dồn về một phía: lịch dồn ngân sách vào các nút sống cạnh vùng mất.
- **Độ dài không đều có ích:** cụm tham lam (độ dài và pha tự do) tốt hơn hoặc bằng pha tối ưu với độ dài đều ở 25/28 ô (1.15–1.21× trung vị). Cái giá của ràng buộc so với khe tự do là 1.25–1.7× NMSE, đổi lấy ít đánh thức hơn 5–15×.
- **Kết quả đứng vững trên kết cấu thứ hai (HBTA), cả hai kiểu kích thích, và trên bản ghi hư hại mà prior lành chưa thấy.** r_cs có thể đánh giá thấp giá trị tuyệt đối trên HBTA (khoảng 3–4×), nhưng **thứ tự xếp hạng lịch đúng ở 277/280 cặp**. Thiết kế chỉ cần thứ tự, nên việc sai giá trị tuyệt đối không ảnh hưởng.
- **Thông điệp thực tế mạnh nhất cho người vận hành:** trên HBTA (100 Hz), duty cycle đồng bộ là thảm hoạ (NMSE khoảng 0.6–0.9); chỉ cần lệch pha các nút đã tốt hơn 6–47× (trung vị khoảng 14×); thiết kế bằng r_cs thêm 1.35–1.54× nữa.
- Hạn chế còn lại: chu kỳ = cửa sổ = 64 mẫu là cố định; chưa thử chu kỳ dài hơn. Chi phí đánh thức mới chỉ được đếm, chưa đưa vào hàm mục tiêu (ví dụ năng lượng = mẫu + c·số lần đánh thức). Thiết kế được làm cho một mẫu mất đã biết; khi có thêm nút chết thì phải tính lại, việc này mất khoảng 10 giây (Hardanger) đến 15 phút (HBTA, một tiến trình), và có thể làm lúc vận hành.

## 11. Đưa chi phí đánh thức vào hàm mục tiêu (`wake_cost_design.py`), XONG 03/10

> ⚠️ **Số liệu c > 0 của mục này đã LỖI THỜI (lỗi tính năng lượng, mục 17). Số đúng ở mục 19:** c = 8: 2.1–2.9×, c = 32: 2.4–17× so với so le; 1.1–2.2× so với gom ngây thơ. Kết quả cũ lưu ở `un_use/results_v1_accounting_bug/`.

Mô hình năng lượng mỗi chu kỳ 64 mẫu: **E = số mẫu ghi + c × số lần đánh thức**. Số lần đánh thức là tổng số đoạn liên tục, tính vòng, của mọi nút. c là chi phí một lần đánh thức (khởi động cảm biến và ADC, đồng bộ đồng hồ, ổn định tín hiệu), quy ra số mẫu tương đương.
- Thời gian khởi động khoảng 1 s tương ứng c ≈ 2 ở Hardanger (2 Hz), nhưng c ≈ 100 ở HBTA (100 Hz). Vì vậy dải c = 8–32 là dải thực tế cho HBTA.
- c ∈ {0, 2, 8, 32}.
- **Mọi lịch có cùng ngân sách năng lượng**, bằng năng lượng của lịch so le chuẩn: E_ref = |A|·(m + c), với m = round(q·64).

Các lịch so sánh:
- `burst_sync`, `burst_stag`, `burst_opt`: mọi nút sống ghi một cụm dài m (năng lượng đúng bằng E_ref).
- `burst_greedy_c0`: thiết kế ở mục 10, làm với c = 0 (ngân sách mẫu |A|·m). Năng lượng thật của nó ở c bất kỳ là |A|·m + c·(số lần đánh thức) ≤ E_ref; phần năng lượng tiết kiệm được bị bỏ phí.
- **`burst_greedy_c`**: một cụm mỗi nút, thiết kế **có tính c**, ngân sách E_ref.
- **`runs_greedy_c`**: số đoạn tuỳ ý mỗi nút, thiết kế có tính c, ngân sách E_ref.

Thuật toán tham lam theo tỉ số lợi / chi phí, trong đó lợi là mức giảm tổng phương sai hậu nghiệm ở nút mất:
- Nước đi một mẫu tốn 1 + c·Δ(số đoạn): mở đoạn mới tốn 1 + c, kéo dài tốn 1, nối hai đoạn tốn 1 − c.
- Nước mở khối b ∈ {2, 4, 8} mẫu liên tục tốn b + c; lợi tính từ hậu nghiệm của cả khối, dùng lazy evaluation. Mở theo khối giúp tham lam không bị cận thị khi c lớn.
- Ở chế độ một cụm, chỉ nút chưa bật mới được mở cụm. Sau khi tham lam xong, chạy 1 vòng coordinate descent trên pha.

Dữ liệu như mục 10: Hardanger (26 bão, 3 mẫu mất, q ∈ {0.25, 0.1}, nugget 1e-6); HBTA (prior UDS, nugget 3e-4, NMSE thật trên 8 bản ghi hư hại NM và 8 SM, 4 mẫu mất, q ∈ {0.25, 0.1}).
File: `wake_parts/`, `wake_logs/`, `wake_cost_rows.json`, `wake_cost_summary.md`.

### 11.1 Kết quả chính (XONG 03/10). Bảng: `results/wake_cost_summary.md`; dòng chi tiết: `wake_cost_rows.json`

Kiểm tra tính đúng đắn: ở c = 0, `burst_greedy_c` trùng thiết kế của mục 10 và `runs_greedy_c` trùng lịch khe tự do (ví dụ Nina, trục đứng, q = 0.25: 0.0678 với 10 lần đánh thức; 0.0542 với 117 lần).

Tỉ số NMSE trung vị (lịch so le / lịch được thiết kế) ở **cùng năng lượng** E_ref. Số lần đánh thức là trung vị.

| Bộ dữ liệu | c | pha tối ưu | thiết kế bỏ qua c (mục 10) | **cụm có tính c** | nhiều đoạn có tính c | đánh thức: so le / cụm c / nhiều đoạn c | cụm c so với thiết kế bỏ qua c |
|---|---|---|---|---|---|---|---|
| Hardanger (12 ô) | 0 | 1.22× | 1.40× | 1.40× | 1.92× | 12 / 10 / 92 | 1.00× |
| | 2 | 1.22× | 1.40× | **1.67×** | 1.67× | 12 / 5 / 6 | 1.15× (1.06–1.41) |
| | 8 | 1.22× | 1.40× | **2.59×** | 2.55× | 12 / 4 / 4 | 1.89× (1.30–2.88) |
| | 32 | 1.22× | 1.40× | **7.93×** | 7.71× | 12 / 6 / 6 | 6.1× (2.1–19) |
| HBTA NM (8 ô) | 0 | 1.18× | 1.35× | 1.35× | 1.59× | 44 / 44 / 224 | 1.00× |
| | 2 | 1.18× | 1.35× | **1.63×** | 1.63× | 44 / 24 / 31 | 1.09× |
| | 8 | 1.18× | 1.35× | **2.09×** | 2.09× | 44 / 13 / 13 | 1.35× |
| | 32 | 1.18× | 1.35× | **2.22×** | 2.21× | 44 / 20 / 20 | 1.59× |
| HBTA SM (8 ô) | 0 | 1.27× | 1.51× | 1.51× | 2.10× | 44 / 44 / 224 | 1.00× |
| | 2 | 1.27× | 1.51× | **1.80×** | 1.80× | 44 / 24 / 31 | 1.15× |
| | 8 | 1.27× | 1.51× | **2.42×** | 2.41× | 44 / 13 / 13 | 1.55× |
| | 32 | 1.27× | 1.51× | **3.23×** | 3.23× | 44 / 20 / 20 | 2.07× |

Lịch cụm có tính c thắng lịch so le ở **mọi ô** (12/12, 8/8, 8/8 cho mỗi c). So với lịch đồng bộ: Hardanger 4–21×, HBTA 16–59×.

Đọc:
- **Khi đánh thức có chi phí, đưa c vào hàm mục tiêu có lợi rõ, và lợi tăng theo c:** so với lịch so le, tốt hơn 1.6–1.8× ở c = 2, 2.1–2.6× ở c = 8, 2.2–7.9× ở c = 32. So với thiết kế bỏ qua c (mục 10), tốt hơn 1.1–6×.
- **Cơ chế:** thiết kế có tính c gom năng lượng vào **ít nút hơn** (Hardanger: 4–6 trên 12 nút; HBTA: 9–33 trên 40–49) với cụm dài hơn. Tiền đánh thức tiết kiệm được chuyển thành mẫu đo: ở c = 32, số mẫu gấp 2–4 lần lịch so le. Ví dụ cực đoan: Hardanger, "một bên đông", trục ngang, q = 0.25, c = 32 cho 6 nút ghi **liên tục**, NMSE 0.0011 so với 0.026 của lịch so le, tốt hơn 23×.
- **Khi c > 0, ràng buộc "một cụm mỗi nút" gần như không làm thiệt gì:** lịch nhiều đoạn tuỳ ý tự co về 4–31 lần đánh thức và cho kết quả trùng lịch theo cụm (tỉ số trung vị 1.00). Như vậy cấu trúc tối ưu **tự nhiên** là mỗi nút một cụm. Chỉ ở c = 0 thì nhiều đoạn mới hơn (1.2–1.4×), nhưng đổi lại phải đánh thức nhiều hơn 5–15×.
- **Thông điệp cho người vận hành:** khi chi phí khởi động cảm biến không nhỏ (c ≥ 8, điển hình ở 100 Hz), đừng rải đều duty cycle cho mọi nút; hãy để r_cs chọn một tập nhỏ nút "chiến lược" ghi các cụm dài.
- Cần kiểm tra (mục 11.2): lợi ích này có phải chỉ do "gom vào ít nút", việc mà một quy tắc ngây thơ cũng làm được, hay r_cs thực sự chọn đúng nút?

### 11.2 Ablation: chỉ là "gom vào ít nút" hay r_cs chọn đúng? (`wake_consolidation_ablation.py`, XONG)

Baseline "gom ngây thơ" ở cùng năng lượng E_ref: chọn **ngẫu nhiên** k nút sống, k ∈ {|A|/4, |A|/3, |A|/2, |A|} (k = |A| chính là lịch so le). Mỗi nút một cụm cùng độ dài L = ⌊E_ref/k⌋ − c, pha ngẫu nhiên; lấy trung vị của 5 lần rút. **k tốt nhất được chọn trên chính dữ liệu test** (oracle, ưu ái baseline). File: `consol_parts/`, `wake_consolidation_summary.md`.

| Bộ dữ liệu | c | so le / thiết kế có tính c | **gom ngây thơ (k oracle) / thiết kế có tính c** | thiết kế thắng | k oracle / \|A\| |
|---|---|---|---|---|---|
| Hardanger | 2 | 1.67× | **1.38× (1.25–1.88)** | 12/12 | 0.33 |
| Hardanger | 8 | 2.59× | **1.37× (1.27–1.83)** | 12/12 | 0.33 |
| Hardanger | 32 | 7.93× | **1.93× (1.29–4.70)** | 12/12 | 0.50 |
| HBTA NM | 2 | 1.63× | **1.55× (1.16–2.20)** | 8/8 | 0.75 |
| HBTA NM | 8 | 2.09× | **1.56× (1.23–1.95)** | 8/8 | 0.33 |
| HBTA NM | 32 | 2.22× | **1.24× (1.10–1.87)** | 8/8 | 0.50 |
| HBTA SM | 2 | 1.80× | **1.79× (1.17–2.03)** | 8/8 | 0.75 |
| HBTA SM | 8 | 2.42× | **1.81× (1.21–2.00)** | 8/8 | 0.41 |
| HBTA SM | 32 | 3.23× | **1.53× (1.09–1.95)** | 8/8 | 0.50 |

Đọc:
- **Lợi ích gồm hai phần.** (i) Gom năng lượng vào ít nút: quy tắc ngây thơ cũng làm được, nhưng phải biết k đúng. Ở Hardanger với c = 32 phần này giải thích khoảng 4× (7.93 / 1.93). (ii) **r_cs chọn đúng nút, pha và độ dài:** thêm **1.24–1.93× (trung vị)** so với gom ngây thơ, **kể cả khi baseline được chọn k tốt nhất trên test**. Thiết kế có tính c thắng ở **84/84 ô** (3 bộ dữ liệu × 3 mức c × tất cả mẫu mất và q).
- Ngoài ra, thiết kế bằng r_cs **không cần biết k**: nó tự quyết định số nút bật từ ngân sách và c, chỉ dựa trên hiệp phương sai lành. Quy tắc ngây thơ thì phải dò k, và k tốt nhất thay đổi theo c và kết cấu (0.33–0.75 |A|).
- Kết luận mục 11: **đưa chi phí đánh thức vào hàm mục tiêu là bước có giá trị thực tế cao nhất của phần thiết kế lịch.** Ở c thực tế cho cảm biến 100 Hz (c ≥ 8), lịch thiết kế tốt hơn lịch so le thông thường 2.1–2.6× (HBTA) và 2.6–7.9× (Hardanger) ở cùng năng lượng, với ít lần đánh thức hơn 2–3 lần.

## 12. Chu kỳ lịch dài hơn cửa sổ ước lượng (`period_design.py`), XONG 03/10

> ⚠️ **Kết luận của mục này đã bị BÁC sau khi sửa lỗi tính năng lượng (mục 19):** lợi ích của chu kỳ dài cho lịch thiết kế chủ yếu là do lỗi. Sau khi sửa, P = 64 tốt nhất hoặc chỉ kém dưới 3 % ở mọi ô; Hardanger c = 32: 18.3× ở P = 64, 18.4× ở P = 128, 13.5× ở P = 256, 15.7× ở P = 512.

Câu hỏi: nếu mỗi nút chỉ đánh thức một lần mỗi P = 64·k mẫu (k = 2, 4, 8), số lần đánh thức trên một đơn vị thời gian giảm k lần, nên tiết kiệm được chi phí c. Đổi lại, khoảng tắt dài hơn cửa sổ ước lượng (64 mẫu), và một nút có thể tắt suốt cả một cửa sổ. Có tồn tại chu kỳ tối ưu không?

Thiết lập:
- **Bộ ước lượng giữ nguyên** như lúc triển khai: Gauss liên hợp trên các cửa sổ 64 mẫu không chồng nhau. Với chu kỳ P có P/64 kiểu cửa sổ, mỗi kiểu một mặt nạ, một ma trận gain và một r_cs. r_cs của chu kỳ là trung bình; NMSE thật dùng gain K_(k mod P/64) cho cửa sổ thứ k.
- **Cùng tốc độ năng lượng:** E_P = (P/64)·|A|·(m + c) mỗi chu kỳ (năng lượng = số mẫu + c·số đoạn), m = round(q·64).
- **Các lịch:**
  - `stag64`: so le, một cụm m mẫu mỗi 64 mẫu (mốc của mục 10–11).
  - `stagP`: chu kỳ dài ngây thơ. Mỗi nút một cụm mỗi P, độ dài (P/64)·m + (P/64 − 1)·c (năng lượng đánh thức tiết kiệm được đổi thành mẫu), pha ngẫu nhiên, trung vị của 5 lần rút.
  - `greedyP_c`: tham lam có tính c trên toàn chu kỳ P, mỗi nút một đoạn (vòng) mỗi chu kỳ. Hiệp phương sai hậu nghiệm là chéo khối theo cửa sổ, nên mỗi mẫu chỉ cập nhật cửa sổ của nó. Có mở khối b ∈ {2, 4, 8} với lazy evaluation; **không** tinh chỉnh pha ở mọi P để so sánh nhất quán (mục 10 cho thấy tinh chỉnh pha chỉ thêm khoảng 5 %).
- **Lưới:** P ∈ {64, 128, 256, 512} (Hardanger) và {64, 128, 256} (HBTA); c ∈ {0, 8, 32}; q ∈ {0.25, 0.1}. Mẫu mất và dữ liệu test như mục 10–11.
- File: `period_parts/`, `period_logs/`, `period_rows.json`, `period_summary.md`.

**Ghi chú triển khai.** Lượt chạy đầu (vòng lặp Python quét cả chu kỳ ở mỗi bước) quá chậm, khoảng 2.5 giờ, nên đã dừng giữa chừng; log lưu ở `un_use/results_superseded/period_logs_v1_slow/`. Bản nhanh giữ sẵn tử số và đường chéo của từng khe, cập nhật hạng 1 tại chỗ bằng BLAS `dger` và theo dõi (điểm đầu, độ dài) của từng cụm. Kiểm tra: bản nhanh cho **đúng** kết quả bản chậm (HBTA, random_k18, q = 0.1, P = 128, c = 0: NM 0.0580), còn bước tham lam nhanh hơn khoảng 20×.

### 12.1 Kết quả (XONG, 32/32 tiến trình). Bảng: `results/period_summary.md`; dòng chi tiết: `period_rows.json`

Tỉ số NMSE trung vị **stag64 / lịch** (càng lớn càng tốt) ở cùng tốc độ năng lượng; trong ngoặc là số lần đánh thức mỗi 64 mẫu của lịch thiết kế (trung vị). Lịch thiết kế ở mọi P **không** tinh chỉnh pha, nên giá trị ở P = 64 thấp hơn mục 11 khoảng 2 %.

| Bộ dữ liệu | c | thiết kế P = 64 | P = 128 | P = 256 | P = 512 | so le dài ngây thơ (P = 128 / 256 / 512) | P tốt nhất cho thiết kế (số ô) |
|---|---|---|---|---|---|---|---|
| Hardanger | 0 | **1.28×** (10) | 1.17× (5.5) | 1.03× (3.0) | 0.74× (1.5) | 0.77 / 0.69 / 0.57× | 64: 10, 128: 2 |
| Hardanger | 8 | 2.53× (4.0) | **2.67×** (3.0) | 2.51× (2.2) | 2.30× (1.5) | 1.37 / 1.44 / 1.42× | 128: 8, 256: 3, 512: 1 |
| Hardanger | 32 | 7.76× (5.5) | 11.4× (3.2) | 11.9× (2.0) | **14.5×** (1.2) | 3.09 / 4.81 / 5.96× | 256: 5, 512: 7 |
| HBTA NM | 0 | **1.30×** (44) | 1.17× (22) | 1.10× (11) | | 0.83 / 0.74× | 64: 8 |
| HBTA NM | 8 | **2.16×** (13) | 1.79× (9.8) | 1.71× (7.8) | | 1.14 / 1.21× | 64: 5, 128: 3 |
| HBTA NM | 32 | 2.41× (20) | **2.57×** (12) | 2.56× (6.6) | | 1.94 / 2.18× | 128: 2, 256: 6 |
| HBTA SM | 0 | **1.40×** (44) | 1.19× (22) | 1.00× (11) | | 0.77 / 0.68× | 64: 8 |
| HBTA SM | 8 | **2.50×** (13) | 2.13× (9.8) | 2.01× (7.8) | | 1.15 / 1.22× | 64: 5, 128: 2, 256: 1 |
| HBTA SM | 32 | 3.75× (20) | 3.66× (12) | **3.81×** (6.6) | | 2.16 / 2.64× | 64: 1, 128: 1, 256: 6 |

Đọc:
- **Không có một chu kỳ tốt nhất cho mọi trường hợp. P tối ưu tăng theo chi phí đánh thức c, và giảm theo tốc độ dao động của kết cấu so với tần số lấy mẫu.**
  - c = 0: chu kỳ ngắn nhất (64) luôn tốt nhất; kéo dài chu kỳ chỉ thêm khoảng tắt mà không tiết kiệm gì. Ở Hardanger, P = 512 còn kém lịch so le 64.
  - c = 8: Hardanger thích P = 128 (2.67×); HBTA thích P = 64 (2.2–2.5×), vì ở 100 Hz cửa sổ 64 mẫu chỉ là 0.64 s, và khoảng tắt dài bỏ lỡ dao động nhanh.
  - c = 32: Hardanger lợi rất lớn từ chu kỳ dài (7.8× → **14.5×** ở P = 512, chỉ 1.2 lần đánh thức mỗi 64 mẫu). HBTA gần như phẳng (2.4–2.6× NM; 3.7–3.8× SM), nghiêng nhẹ về P = 256 (6/8 ô).
- **Chu kỳ dài ngây thơ chỉ có lợi khi c rất lớn**, và luôn thua lịch thiết kế ở cùng P: ở c = 32 thì 1.9–6.0× so với 2.4–14.5×.
- **Ý nghĩa cho thiết kế:** chu kỳ là một biến thiết kế, phải chọn **cùng** với lịch. r_cs cho phép so sánh các chu kỳ trước khi triển khai, chỉ từ dữ liệu lành và giá trị c. Quy tắc kinh nghiệm: kết cấu chậm (tương quan thời gian dài so với khoảng lấy mẫu) và c lớn thì nên dùng chu kỳ dài; kết cấu nhanh thì nên dùng chu kỳ ngắn.
- **Hạn chế:** bộ ước lượng vẫn dùng cửa sổ 64 mẫu. Với chu kỳ dài, một bộ ước lượng có cửa sổ dài hơn (Kalman/VAR) có thể tận dụng các cụm ở cửa sổ kế bên, và nhiều khả năng làm chu kỳ dài tốt hơn nữa (việc số 5).

## 13. Đánh giá: VS4 có viết thành bài độc lập được không? (03/10/2026)

**Kết luận: được, nhưng phải đổi tựa và trục.** Không giữ trục "Correlation versus Frequency Sparsity"; chuyển trọng tâm sang **thiết kế lịch bật/tắt theo năng lượng**.

Vì sao tựa hiện tại yếu:
1. **Trùng thông điệp VS3.** Kết luận 5 của VS3 (`PAPER_SKELETON_EN.md`) viết *"across sensors the answer is in how they move together, not in sparsity"*; Phụ lục A của VS3 cũng đã cho thấy prior thưa thua 4–100×. Vì vậy VS4 với tựa này sẽ bị đọc là "VS3 thêm chiều thời gian", dễ bị gắn nhãn *incremental* hoặc *salami slicing*.
2. **Kết quả dễ đoán:** Gauss có điều kiện tối ưu theo MMSE cho tín hiệu gần Gauss; GP không gian × thời gian đã có trong văn liệu SHM (Wan & Ni 2019; GPR 2022).
3. **Các phép thử ở đây đã làm yếu thông điệp cũ:** 16.5× thành khoảng 4× (baseline công bằng); HBTA hoà, chưa bao giờ "thưa thắng"; r_cs gần như tự hiển nhiên. VS3 cũng đã giải thích ngoại lệ HBTA (quét sine làm prior lệch).

Phần đủ sức đứng riêng là **thiết kế lịch bằng r_cs** (mục 5b, 10, 11, 12):
- Một cụm mỗi nút: tốt hơn so le 1.35–1.54× trên Hardanger và HBTA (bản ghi hư hại).
- Có chi phí đánh thức: 2.1–7.9× ở c ≥ 8, thắng 84/84 ô; vẫn tốt hơn "gom vào ít nút" ngây thơ (k oracle) 1.24–1.93×.
- Thứ tự r_cs đúng 277/280 cặp; duty cycle đồng bộ là thảm hoạ ở 100 Hz.
- VS3 không làm lập lịch; VS8 (ngân sách cảm biến) cũng không.

| Tiêu chí | Tựa hiện tại | Tựa định vị lại |
|---|---|---|
| Độ mới | thấp–trung bình | trung bình–khá |
| Trùng VS3 | cao | thấp (VS3 chỉ được trích như công cụ) |
| Bằng chứng | mạnh | mạnh |
| Giá trị thực tế | trung bình | cao |
| Rủi ro phản biện | "expected", "incremental" | c đang giả định; đồng bộ đồng hồ; phải phân biệt với lý thuyết sensor scheduling |

**Tựa đề xuất (chốt 03/10, cụm danh từ):** *Energy-aware space–time sampling schedules for virtual sensing with failed and battery-limited wireless sensors.* Các phương án khác và mục lục: `PAPER_TOC.md`.

**Đóng góp:**
- **C1** Bài toán: mất cảm biến + nút sống lấy mẫu một phần, năng lượng = số mẫu + c·số lần đánh thức; Gauss liên hợp không gian × thời gian và r_cs (định nghĩa lại từ đầu để bài tự đứng).
- **C2** Thiết kế lịch tiên nghiệm: so le, theo cụm, có chi phí đánh thức, chu kỳ dài.
- **C3** Biện minh prior tương quan: Hardanger 90/90 ô (~4×); trục NM ↔ SM trong cùng HBTA (19–109× với rộng băng, hoà với băng hẹp). Kèm các giới hạn đã đo: nugget phải chọn bằng CV; r_cs đánh giá thấp trên tín hiệu không dừng; độ lệch do hư hại cần điều chuẩn mà dữ liệu lành không chọn được.

**Việc cần làm trước khi viết:**
1. Xong mục 12 (chu kỳ dài).
2. Giá trị c thực tế từ datasheet: thời gian khởi động gia tốc kế MEMS, năng lượng đánh thức radio của nút SHM (Xnode, Imote2...).
3. Văn liệu sensor scheduling (Krause 2008; greedy sensor selection dựa trên tính submodular; lập lịch cảm biến cho Kalman) và WSN-SHM duty cycling; kiểm trích dẫn bằng thư viện.
4. ~~Độ bền của lịch khi có thêm nút chết~~ **XONG 03/10, mục 14:** lịch cũ vẫn tốt hơn so le ở 109/112 ô; chỉ cần thiết kế lại khi mất nút được ưu tiên.
5. Không bắt buộc: Gauss liên hợp cửa sổ dài (Kalman/VAR).

**Nơi nộp:** Structural Health Monitoring (SAGE) hoặc Structural Control and Health Monitoring; MSSP nếu thêm phân tích lý thuyết; tạp chí IEEE về cảm biến/IoT nếu nhấn mạng không dây (sẽ bị đòi thử phần cứng). Nộp sau hoặc cùng VS3.

**Công sức:** khoảng 1–2 tuần cho thí nghiệm và văn liệu còn lại, cộng 2–3 tuần viết.

## 14. Độ bền của lịch thiết kế khi có thêm nút chết (`robustness_design.py`), XONG 03/10

Câu hỏi: lịch được thiết kế cho mẫu mất O. Nếu sau đó thêm một nút sống e chết, lịch cũ có sụp không, và có cần thiết kế lại không?

Thiết lập: chu kỳ 64, một cụm mỗi nút, thiết kế tham lam có tính c (bản nhanh của `period_design.greedy_period` với P = 64, cùng nước đi như mục 11) cộng 1 vòng tinh chỉnh pha; q = 0.25, c ∈ {0, 8}.
- **Hai cách chọn e:** `heaviest` là nút được thiết kế phân nhiều mẫu nhất (trường hợp xấu nhất cho thiết kế); `random` là 3 nút ngẫu nhiên (seed 99).
- **Ba lịch, đánh giá trên tập mất mới O' = O ∪ {e}, cùng ngân sách E' = |A'|·(m + c):**
  - `stag`: so le trên A'.
  - `design_old`: lịch cũ, bỏ các mẫu của e, không phân bổ lại.
  - `design_new`: thiết kế lại cho O'.
- **Dữ liệu:** Hardanger (2 trục × 3 mẫu mất) và HBTA (4 mẫu mất, NMSE thật trên NM và SM hư hại).
- **File:** `robust_parts/`, `robust_logs/`, `robustness_summary.md`.

### 14.1 Kết quả (XONG). Bảng: `results/robustness_summary.md`

Tỉ số NMSE trung vị (khoảng), đánh giá trên tập mất mới O' = O ∪ {e}:

| Bộ dữ liệu | c | Nút chết thêm | Số ô | so le / lịch cũ | lịch cũ thắng so le | lịch cũ / thiết kế lại | so le / thiết kế lại |
|---|---|---|---|---|---|---|---|
| Hardanger | 0 | nặng nhất | 6 | 1.13× (0.79–1.89) | 3/6 | **1.47×** (1.23–2.09) | 1.67× |
| Hardanger | 0 | ngẫu nhiên | 18 | 1.69× (1.07–2.31) | 18/18 | 0.94× (0.85–1.48) | 1.62× |
| Hardanger | 8 | nặng nhất | 6 | 1.37× (1.23–2.32) | 6/6 | **1.35×** (1.24–2.16) | 1.85× |
| Hardanger | 8 | ngẫu nhiên | 18 | 2.49× (1.24–3.23) | 18/18 | 0.90× (0.84–2.68) | 2.30× |
| HBTA NM | 0 | nặng nhất | 4 | 1.20× | 4/4 | 1.10× | 1.29× |
| HBTA NM | 0 | ngẫu nhiên | 12 | 1.28× | 12/12 | 1.01× | 1.30× |
| HBTA NM | 8 | nặng nhất | 4 | 1.47× | 4/4 | 1.02× | 1.46× |
| HBTA NM | 8 | ngẫu nhiên | 12 | 1.47× | 12/12 | 1.02× | 1.49× |
| HBTA SM | 0 | nặng nhất | 4 | 1.28× | 4/4 | 1.20× | 1.56× |
| HBTA SM | 0 | ngẫu nhiên | 12 | 1.43× | 12/12 | 1.05× | 1.61× |
| HBTA SM | 8 | nặng nhất | 4 | 1.80× | 4/4 | 0.98× | 1.84× |
| HBTA SM | 8 | ngẫu nhiên | 12 | 1.90× | 12/12 | 1.03× | 1.97× |

Đọc:
- **Lịch thiết kế suy giảm êm khi có thêm nút chết.** Lịch cũ, chỉ bỏ nút chết mà không phân bổ lại, vẫn tốt hơn lịch so le ở **109/112 ô**. Ba ô thua đều ở Hardanger, c = 0, khi nút chết đúng là nút được lịch dồn nhiều mẫu nhất.
- **Khi mất nút ngẫu nhiên, gần như không cần thiết kế lại** (lịch cũ / thiết kế lại khoảng 0.9–1.05×). Lưu ý: tỉ số < 1 một phần do so sánh không cân bằng. Nút ngẫu nhiên thường là nút lịch cho ngủ, nên lịch cũ giữ gần đủ năng lượng E, trong khi thiết kế lại bị giới hạn ở E' = |A'|(m + c) nhỏ hơn. Ngoài ra thuật toán tham lam không bảo đảm tối ưu.
- **Khi mất đúng nút quan trọng nhất, nên thiết kế lại:** ở Hardanger, thiết kế lại lấy lại được 1.35–1.47×; ở HBTA lợi ích nhỏ hơn (0–20 %), vì ở đó ngân sách rải trên nhiều nút (40–49 nút sống).
- **Quy tắc vận hành:** khi một nút chết, chỉ cần thiết kế lại (mất vài giây đến vài phút) nếu nút đó nằm trong tập nút được ưu tiên của lịch. Thông tin này có sẵn từ chính lịch thiết kế.

## 15. Giá trị c thực tế từ datasheet và tài liệu nút SHM không dây (03/10/2026)

**Quy đổi.** c là năng lượng một lần đánh thức chia cho năng lượng một mẫu. Nếu công suất lúc khởi động hoặc đồng bộ xấp xỉ công suất lúc ghi (nút đều ở trạng thái active), thì
**c ≈ t_đánh_thức × f_s × (P_đánh_thức / P_ghi) ≈ t_đánh_thức × f_s**,
với f_s là tần số mẫu đầu ra (Hardanger 2 Hz, HBTA 100 Hz). Nếu năng lượng radio cho mỗi mẫu đáng kể thì P_ghi lớn hơn và c nhỏ hơn; xem đây là ước lượng đúng trong khoảng hệ số 2.

**Thời gian đánh thức theo từng khâu (đã kiểm nguồn):**

| Khâu | Thời gian | Nguồn |
|---|---|---|
| Gia tốc kế MEMS ADXL355: standby → đo | < 10 ms (thang 2 g, sai khác < 1 mg) | Datasheet ADXL354/ADXL355 Rev. 0, Bảng 2 "Turn On Time" (đã đọc trực tiếp bản PDF) |
| ADXL355: tắt nguồn → standby | < 10 ms | như trên |
| ADXL355: dòng khi đo / standby | 200 µA / 21 µA (LDO bật) | như trên |
| Gia tốc kế Epson M-A352 (dùng với Xnode): khởi động từ tắt nguồn / từ sleep | 900 ms / 16 ms (đã kiểm toàn văn); dòng sleep **1.3 mA điển hình (2.0 mA tối đa), theo datasheet M-A352AD (kiểm 03/10; bài Sensors 2020 tự mâu thuẫn: Bảng 2 ghi 1.1, văn bản ghi 1.3)**; trung bình 13.2 mA; Xnode + M-A352 trung bình khoảng 180 mA | Veluthedath Shajihan, Chow, Mechitov, Fu, Hoang, Spencer (2020), *Sensors* 20(15):4169, doi:10.3390/s20154169 (PMC7436125) |
| Nút Xnode: khởi tạo sau khi được đánh thức | 0.92 s; bắt đầu lấy mẫu khoảng 0.9 s sau trigger; khoảng 170 mA khi đo; 365 µA khi chờ (thiết kế demand-based) | Fu, Hoang, Mechitov, Kim, Zhang, Spencer (2018), *Sensors* 18(12):4480, doi:10.3390/s18124480 (PMC6308715; đã kiểm toàn văn) |
| Đồng bộ thời gian trước khi đo (Imote2/ISHMP, ước lượng drift) | khoảng 30 s (phát beacon trước khi đo; trên cầu Jindo việc tái đồng bộ mất 30 s); drift đồng hồ Imote2 khoảng 50 µs/s | **Xác nhận qua nguồn thứ cấp:** Li, Mechitov, Kim, Spencer (2016), *SCHM* 23(3):470–486, doi:10.1002/stc.1782 (đã đọc toàn văn), trích Nagayama & Spencer (2007), NSEL Report No. 1 (bản gốc bị chặn tải). Khi trích nên ghi cả hai |
| Đồng bộ cải tiến (Xnode) | thời gian chờ trước khi đo được rút ngắn đáng kể; **con số "< 1 s" có trong luận án Fu (2019, UIUC), so với 30 s của đồng bộ kiểu cũ; bài SCHM 2021 không nêu thời lượng (kiểm 03/10)** (bài bị khoá, tóm tắt không nêu thời lượng); sai số đồng bộ < 15–20 µs | Fu, Mechitov, Hoang, Kim, Memon, Spencer (2021), *SCHM* 28(1):e2643, doi:10.1002/stc.2643; Veluthedath Shajihan et al. (2020) |
| Radio IEEE 802.15.4 CC2420: khởi động thạch anh | khoảng 1.0 ms | Datasheet TI CC2420 SWRS041c, tr. 12: 1.0 ms điển hình, tải 16 pF (đã kiểm 03/10) |

**c tương ứng** (lấy P_đánh_thức ≈ P_ghi):

| Kịch bản đánh thức | t_đánh_thức | c ở 2 Hz (kiểu Hardanger) | c ở 100 Hz (kiểu HBTA) |
|---|---|---|---|
| Chỉ cảm biến chuyển standby → đo (nút luôn bật) | ≈ 10–20 ms | 0.02–0.04 | 1–2 |
| Nút ngủ nhẹ, giữ đồng hồ đồng bộ; cảm biến dậy từ sleep | ≈ 16 ms (+ radio khoảng 1 ms) | ≈ 0.03 | ≈ 2 |
| Nút ngủ sâu, khởi động lại hoàn toàn | ≈ 0.9 s | ≈ 2 | ≈ 90 |
| Ngủ sâu + đồng bộ cải tiến (giả định đồng bộ khoảng 1 s; **chưa xác nhận**) | ≈ 1–2 s | ≈ 2–4 | ≈ 100–200 |
| Ngủ sâu + đồng bộ kiểu cũ (30 s) | ≈ 30 s | ≈ 60 | ≈ 3000 |

Đọc:
- **Kịch bản "chỉ cảm biến" gần như không tiết kiệm năng lượng.** Gia tốc kế chỉ tiêu 0.2 mA, trong khi cả nút tiêu 170–180 mA. Duty cycling có ý nghĩa năng lượng phải là duty cycling **cả nút** (vi điều khiển, radio, cảm biến); khi đó t_đánh_thức cỡ 16 ms (ngủ nhẹ) đến 1–2 s (ngủ sâu).
- **Hardanger (2 Hz):** nút hiện đại ngủ sâu cộng đồng bộ cải tiến cho **c ≈ 2–4**, nằm trong lưới đã thử (c = 2 và 8). Kết quả mục 11 ở c = 2 (lịch thiết kế tốt hơn so le 1.67×) và c = 8 (2.59×) là dải thực tế. Ngủ nhẹ cho c ≈ 0, ứng với mục 10. Đồng bộ kiểu cũ 30 s cho c ≈ 60, nằm ngoài lưới; xu hướng ở mục 11–12 cho thấy lợi ích còn lớn hơn và nên dùng chu kỳ dài.
- **HBTA (100 Hz):** ngủ nhẹ cho **c ≈ 1–2**, tức kết quả c = 2 (lịch thiết kế tốt hơn so le 1.6–1.8×) là thực tế. Nhưng **ngủ sâu cho c ≈ 90–200**, vượt xa lưới đã thử (tối đa 32) và cũng vượt chu kỳ đã thử (tối đa 256 mẫu, tức 2.56 s). Ở chế độ này, đánh thức mỗi vài giây là vô nghĩa. Bài toán trở thành **lập lịch phiên đo** (mỗi vài phút đánh thức một số nút ghi cụm dài), và cần bộ ước lượng cửa sổ dài (Kalman/VAR, việc số 5), vì với cửa sổ 64 mẫu thì đa số cửa sổ không có dữ liệu.
- **Hệ quả cho bài:**
  1. Lưới c ∈ {0, 2, 8, 32} phủ kịch bản ngủ nhẹ cho cả hai tần số, và kịch bản ngủ sâu cho kết cấu chậm (2 Hz).
  2. Phải nói rõ: với nút ngủ sâu ở tần số cao, cần mở rộng sang chu kỳ dài cỡ phút. Đây là hạn chế và là hướng tiếp theo.
  3. Quy đổi c ≈ t_đánh_thức × f_s cho người đọc một công thức đơn giản để đặt c từ datasheet của phần cứng mình đang dùng.
- **Cần kiểm thêm bằng thư viện trước khi trích:** thời lượng đồng bộ của Fu et al. 2021 (con số < 1 s chưa xác nhận); thời gian khởi động thạch anh CC2420; dòng sleep của M-A352 (1.1 hay 1.3 mA). *Cập nhật 03/10 sau khi tra văn liệu:* con số 30 s đã xác nhận qua Li et al. 2016; tác giả hai bài Sensors 2018 và 2020 đã có đủ (xem `LITERATURE_related_work.md`, nhánh A).
- **Ảnh hưởng tới kết luận:** khởi tạo Xnode 0.92 s đã xác nhận, nên riêng phần khởi động lại đã cho c ≈ 2 ở 2 Hz và c ≈ 90 ở 100 Hz. Dải c ≈ 2–4 cho Hardanger vẫn đứng (cận dưới chắc chắn, cận trên phụ thuộc thời lượng đồng bộ).

## 16. CHỐT (03/10/2026)

**Mức tạp chí kỳ vọng:** viết theo hướng định vị lại (thiết kế lịch theo năng lượng, mục 13) thì nhắm **Q2 thực tế, có cơ hội ở tạp chí SHM chuyên ngành nhóm Q1**. Q3 là mức sàn an toàn, không phải mức trần. Nếu giữ tựa cũ "Correlation versus Frequency Sparsity" thì chỉ khoảng Q2–Q3, và có rủi ro bị từ chối vì *incremental* (trùng VS3).

**Cơ sở:** dữ liệu thật trên 2 kết cấu (gồm bản ghi hư hại); đóng góp mới là thiết kế lịch bằng r_cs (1.35–1.54×; 2–8× khi có chi phí đánh thức; 84/84 ô; thứ tự 277/280 cặp; bền khi mất thêm nút: 109/112 ô; chọn được chu kỳ); kiểm soát kỹ (baseline công bằng, CV nugget, ablation có oracle, NM ↔ SM, c từ datasheet).

**Điều kiện để đạt Q2/Q1:**
1. Đổi tựa và trục như mục 13.
2. Đối chiếu văn liệu sensor scheduling và WSN-SHM duty cycling.
3. Kiểm 3 trích dẫn ở mục 15.
4. Nói thẳng các hạn chế: 100 Hz ngủ sâu (c ≈ 90–200) ngoài lưới; r_cs đánh giá thấp sai số khi tín hiệu không dừng; độ lệch do hư hại cần điều chuẩn mà dữ liệu lành không chọn được.

**Thứ tự nộp:** Structural Health Monitoring (SAGE) hoặc Structural Control and Health Monitoring, rồi J. Civil Structural Health Monitoring hoặc Sensors, dự phòng Smart Structures and Systems. Kiểm lại xếp hạng SJR/JCR hiện hành trước khi chọn. Nộp sau hoặc cùng VS3.

## 17. Quy luật "ít nút, cụm dài": phân tích cơ chế (`burst_law_analysis.py`), XONG 03/10

Giả thuyết dựa trên **định lý giá trị biên** (marginal value theorem, Charnov 1976, sinh thái học kiếm ăn). Một cụm dài L trên nút a tốn L + c đơn vị năng lượng và giảm sai số kỳ vọng ở nút mất một lượng g_a(L). g_a bão hoà vì các mẫu liền nhau tương quan. Độ dài cụm tối ưu là độ dài cho lợi ích trên năng lượng lớn nhất:
- **L\*_a(c) = argmax_L g_a(L) / (L + c)**, tức tiếp tuyến kẻ từ điểm (−c, 0) tới đường cong g_a.
- Nếu g = A·(1 − e^(−L/τ)) thì L\* ≈ √(2cτ) khi c ≪ τ, và L\* ≈ τ·ln(c/τ) khi c ≫ τ.
- Số nút được bật ≈ năng lượng / (L\* + c). Chu kỳ dài hơn cửa sổ 64 mẫu chỉ có lợi khi L\* vượt 64.

Cách kiểm:
1. Tính đường cong g_a(L), L = 1…64, cho từng nút sống trực tiếp từ hiệp phương sai lành. Cụm đặt giữa cửa sổ, mọc dần sang hai phía. Phép tính trên ma trận con (mẫu của nút mất cộng cửa sổ của nút a) là chính xác cho vết hậu nghiệm. Ước lượng τ_a; dự đoán L\*_a(c).
2. Chạy lại thiết kế tham lam có tính c (P = 64, ngân sách |A|(m + c), như mục 11), ghi lại độ dài cụm của từng nút. So sánh với dự đoán.
3. **Kiểm cách tính năng lượng:** mô hình hiện tại tính một nút ghi **liên tục cả chu kỳ** là 1 lần đánh thức mỗi chu kỳ, trong khi ngoài thực tế nút đó không cần đánh thức lại. Đếm xem các lịch thiết kế có bao nhiêu nút như vậy. Nếu nhiều, kết luận về chu kỳ dài ở mục 12 có thể bị ảnh hưởng bởi cách tính này.

Dữ liệu: Hardanger (2 trục × 3 mẫu mất) và HBTA (4 mẫu mất); q ∈ {0.25, 0.1}; c ∈ {0, 2, 8, 32}. File: `law_parts/`, `law_logs/`, `burst_law_summary.md`.

### 17.1 Kết quả (XONG). Bảng đầy đủ: `results/burst_law_summary.md`

**Thang thời gian bão hoà τ của đường cong g_a(L)** (trung vị theo nút):

| Kết cấu | τ (mẫu) | τ (giây) |
|---|---|---|
| Hardanger, trục ngang | 17–19 | 9–9.3 |
| Hardanger, trục đứng | 28–31 | 14–15 |
| HBTA | 24–26 | 0.24–0.26 |

**Độ dài cụm của lịch thiết kế so với dự đoán** (trung vị qua mẫu mất và q):

| c | Hardanger: cụm thiết kế | Hardanger: L\* dự đoán | HBTA: cụm thiết kế | HBTA: L\* dự đoán | Số nút bật (Hardanger / HBTA) |
|---|---|---|---|---|---|
| 0 | 4–18 | 1 | 2–12 | 1–5 | 8–12/12; 35–49/40–49 |
| 2 | 10–58 | 5–14 | 14–21 | 6–8 | 2–11/12; 12–33 |
| 8 | 30–64 | 14–24 | 60–62 | 10 | 3–5/12; 9–20 |
| 32 | 61–64 | 23–35 | 64 | 32–38 | 5–6/12; 16–25 |

Spearman(L\* dự đoán, cụm thiết kế) = **0.89** (80 ô); tỉ số cụm thiết kế / dự đoán trung vị = **2.8**.

Đọc:
- **Quy luật đúng về hướng, sai về độ lớn.** Khi c tăng, cụm dài ra và số nút bật giảm (nhưng tăng nhẹ lại ở c = 32 vì ngân sách E = |A|(m + c) cũng tăng). Công thức định lý giá trị biên dùng đường cong của từng nút riêng lẻ dự đoán đúng thứ hạng (Spearman 0.89), nhưng **dự đoán cụm ngắn hơn khoảng 2.8 lần**. Lý do: khi nhiều nút cùng bật, nút mới đem lại ít thông tin hơn (trùng lặp không gian), nên kéo dài cụm sẵn có lợi hơn mở cụm mới. Muốn khớp về độ lớn phải đưa sự suy giảm này vào công thức.
- **Giả thuyết "kết cấu chậm thì chu kỳ dài" không được ủng hộ:** τ đo theo mẫu gần như bằng nhau ở hai cầu (17–31 và 24–26 mẫu), vì tần số lấy mẫu của mỗi cầu vốn đã chọn theo dao động của nó. Khác biệt về chu kỳ tối ưu giữa hai cầu ở mục 12 không giải thích được bằng τ.
- **⚠️ Phát hiện lỗi cách tính năng lượng.** Ở c ≥ 8, lịch thiết kế chạm trần 64 mẫu: nhiều nút **ghi liên tục cả chu kỳ**. Ở c = 32 gần như mọi nút bật đều như vậy (Hardanger 6/6; HBTA 11–24 nút). Mô hình hiện tại vẫn tính mỗi nút như vậy 1 lần đánh thức mỗi chu kỳ, trong khi nút ghi liên tục ngoài thực tế không phải đánh thức lại.
  - Mục 10 (c = 0): **không ảnh hưởng**.
  - c = 2: ảnh hưởng rất nhỏ (0–1 nút ghi liên tục).
  - c = 8 và c = 32 ở mục 11: lịch thiết kế bị **phạt oan**, nên các con số 2–8× là **bảo thủ**.
  - Mục 12: **kết luận chu kỳ dài có thể một phần do lỗi này**, vì chu kỳ dài làm nút ghi liên tục bị phạt ít lần hơn. Con số Hardanger 7.8× → 14.5× cần kiểm lại.
  - Mục 14 (c = 8): ảnh hưởng nhẹ.
- **Đề xuất:** sửa cách tính (nút ghi liên tục cả chu kỳ = 0 lần đánh thức; bước kéo dài làm cụm phủ kín chu kỳ được hoàn lại c), chạy lại mục 11, 12 và phần c = 8 của mục 14, rồi phân tích lại quy luật. **Chờ người dùng đồng ý.**
- **Về mục Discussion:** quy luật chưa đủ sạch để thành mục riêng; giữ phần giải thích cơ chế ở cuối 5.3.

## 18. Hình và bảng cho bài báo (03/10/2026)

- **Mã:** `feasibility/code/make_figures.py` (Fig. 1–7, đọc từ `results/`; Fig. 1–2 chạy lại thiết kế Hardanger, mất khoảng vài phút) và `feasibility/code/make_tables.py` (Bảng 1 phần số bản ghi, Bảng 3, Bảng 4).
- **Kết quả:** `manuscript/figures/fig*.png` (300 dpi) và `.svg`; chú thích ở `manuscript/figures/captions.md`; bảng ở `manuscript/tables/tables.md`.
- **Số mới tính khi vẽ Fig. 4:** trên các lịch theo cụm của HBTA (mục 10), NMSE thật / r_cs trung vị **2.6×**, Spearman **0.88**; Hardanger 90 điểm: Spearman 0.99, tỉ số 0.85. Con số 4.7–7× (mục 3.2) là của lấy mẫu ngẫu nhiên; khi viết 5.2 phải tách rõ.
- **Số đếm dữ liệu (kiểm từ cache):** Hardanger 307 bản ghi huấn luyện (LowWind, StormRoar, StormTor, normal_2014_09), 26 bản ghi test (StormOle, StormUrd), mỗi bản ghi 3600 mẫu; HBTA NM/SM: 16 đoạn × 58 kênh × 8192 mẫu.
- **Phần tạm thời (†):** Fig. 6 (c ≥ 8), Fig. 7, Bảng 3 (c ≥ 8 và toàn bộ phần chu kỳ), Bảng 4 (c = 8). Vẽ lại bằng hai script trên sau khi sửa cách tính năng lượng.
- **Lưu ý môi trường:** matplotlib trong venv không xuất được PDF (lỗi nạp DLL fontTools do đường dẫn venv quá dài), nên bản vector là SVG.

## 19. Sửa cách tính năng lượng và chạy lại (03/10/2026), XONG

**Lỗi (phát hiện ở mục 17).** Một nút ghi trọn chu kỳ bị tính 1 lần đánh thức mỗi chu kỳ. Đúng ra nút đó không bao giờ ngủ, nên không tốn lần đánh thức nào.

**Sửa (mã):**
- `runs_of` (`wake_cost_design.py`, `period_design.py`) và `wakeups` (`burst_design.py`): hàng ghi trọn chu kỳ = 0 lần đánh thức.
- `delta_runs`: lấp khe cuối cùng của một cụm = −1 lần đánh thức.
- `period_design.greedy_period`: nước mở rộng lấp khe cuối có chi phí 1 − c (hoàn lại c).
- `wake_consolidation_ablation.naive`: nút được phép ghi liên tục với chi phí 64; thêm k = ⌊E/64⌋ vào các k thử.
- `wake_cost_design.run_cell`: thiết kế theo cụm dùng bản nhanh `greedy_period` (trùng khớp bản chậm, kiểm bằng `check_accounting_fix.py` ở c = 2, 8, 32).

**Kiểm tra (`check_accounting_fix.py`, Hardanger dọc, Nina, q = 0.25):** năng lượng đúng bằng ngân sách; bản nhanh và chậm cho cùng mặt nạ. c = 32: 8 nút ghi liên tục, 1 cụm 32 mẫu, 1 lần đánh thức.

**Chạy lại:** `rerun_accounting_fix.py` (64 tác vụ, 11 tiến trình; lượt đầu bị dừng ở giới hạn 2 giờ sau 20 tác vụ, phần còn lại chạy bằng `--resume` trong tiến trình độc lập). Không tác vụ nào lỗi. Kết quả cũ: `un_use/results_v1_accounting_bug/`.

### 19.1 Kết quả mới (bảng đầy đủ: `manuscript/tables/tables.md`, Bảng 3–4)

Tỉ số NMSE trung vị so le / thiết kế (khoảng), chu kỳ 64:

| Bộ dữ liệu | c = 2 | c = 8 (cũ → mới) | c = 32 (cũ → mới) | Gom ngây thơ (k oracle) / thiết kế, c = 2 / 8 / 32 |
|---|---|---|---|---|
| Hardanger | 1.67× | 2.59 → **2.92×** | 7.93 → **17.35×** (3.5–140) | 1.41 / 1.57 / 2.22× |
| HBTA NM | 1.63× | 2.09 → **2.13×** | 2.22 → **2.37×** | 1.47 / 1.57 / 1.12× |
| HBTA SM | 1.80× | 2.42 → **2.54×** | 3.23 → **3.66×** | 1.77 / 1.86 / 1.19× |

- Thiết kế thắng so le, đồng bộ và gom ngây thơ ở **84/84 ô**. c = 0 không đổi (đúng như kỳ vọng).
- Thiết kế có tính c tốt hơn thiết kế cho c = 0: trung vị 1.13× (c = 2), 1.70× (c = 8), 3.71× (c = 32).
- Số lần đánh thức của thiết kế / so le: 0.42–0.52 (c = 2), 0.17 (c = 8), 0.02–0.08 (c = 32).
- **Hardanger c = 32, vì sao 17×:** ngân sách E = 12 × (16 + 32) = 576. Lịch so le tiêu 384 cho đánh thức, chỉ còn 192 mẫu. Thiết kế cho 8 nút ghi liên tục (512 mẫu, 0 lần đánh thức) cộng 1 cụm. Trước khi sửa, mỗi nút ghi liên tục tốn 96, nên chỉ được khoảng 6 nút.
- **Phần lớn lợi ích ở c = 32 trên HBTA là do gom năng lượng:** thiết kế chỉ hơn gom ngây thơ có k oracle 1.12–1.19×. Ở Hardanger, chọn đúng nút vẫn đáng 2.2×.

**Cơ chế (mục 17 chạy lại):** dự đoán L* theo định lý giá trị biên vẫn đúng thứ hạng (Spearman 0.88, 80 ô) và ngắn hơn thực tế 2.78×. Số nút thức **không đơn điệu theo c**: c = 8 ít nhất (Hardanger 3–6/12, HBTA 9–21/40–49), c = 32 tăng lại (7–9/12; 23–37) vì phần lớn ghi liên tục (5–8; 21–36). Khi đánh thức đủ đắt, duty cycling biến mất và lịch trở thành bài toán **chọn nút nào luôn bật**.

**Chu kỳ (mục 12 chạy lại) — kết luận cũ bị bác:**

| Bộ dữ liệu | c | P = 64 | 128 | 256 | 512 |
|---|---|---|---|---|---|
| Hardanger | 8 | **2.87×** | 2.72× | 2.51× | 2.30× |
| Hardanger | 32 | 18.34× | **18.35×** | 13.50× | 15.70× |
| HBTA NM | 32 | 2.58× | 2.57× | **2.61×** | – |
| HBTA SM | 32 | 3.95× | 3.93× | **4.01×** | – |

- P = 64 tốt nhất ở c ≤ 8, và ở c = 32 các chu kỳ chênh nhau dưới 3 % (trừ Hardanger P ≥ 256, kém hơn). Lý do: ở c lớn, thiết kế ở P = 64 đã cho nút ghi liên tục, không cần đánh thức, nên kéo dài chu kỳ không thêm gì.
- Chu kỳ dài chỉ có lợi cho lịch so le ngây thơ (Hardanger c = 32: 3.1–6.0× so với so le P = 64), vẫn kém xa lịch thiết kế.
- **Hệ quả cho bài:** bỏ quy tắc "chọn chu kỳ bằng r_cs"; thay bằng "chu kỳ bằng cửa sổ ước lượng là đủ". Fig. 7 giữ lại như kết quả đơn giản hoá (hoặc chuyển vào phụ lục).

**Độ bền (mục 14, c = 8 chạy lại):** lịch cũ vẫn thắng so le ở **109/112 ô**. Thiết kế lại khi mất nút nặng nhất: Hardanger 1.28× (c = 8; 1.47× ở c = 0), HBTA 1.05–1.28×.

**Hình và bảng đã cập nhật:** Fig. 1b, 2, 6, 7 (`make_figures.py`); Bảng 3–4 (`make_tables.py`, `manuscript/tables/tables.md`). Văn bản đã cập nhật: `PAPER_SKELETON_EN.md`, `PAPER_OUTLINE.md`, `PAPER_TOC.md`, `manuscript/01_introduction.md`, `manuscript/03_method.md`, `manuscript/figures/captions.md`.



## 20. Đường cong sai số – năng lượng và ví dụ khôi phục (05/10/2026), XONG

Mã: `feasibility/code/energy_curve.py` (c = 2; m = 3, 6, 10, 16, 24, 32 mẫu/chu kỳ P = 64; so le = trung vị 5 lần rút; thiết kế = `greedy_period` + `burst_phase_refine`). Kết quả: `feasibility/results/energy_curve_rows.json`, `energy_curve_summary.md`. Hình: `manuscript/figures/fig8_energy_curve.png` (`make_figures.py energy`).

| Data | m (q) | E / E_cont | NMSE sync | NMSE staggered | NMSE design | energy saving of design at the staggered error (median, range) |
|---|---|---|---|---|---|---|
| Hardanger | 3 (0.05) | 0.078 | 0.5104 | 0.3584 | 0.2101 | – |
| Hardanger | 6 (0.09) | 0.125 | 0.4010 | 0.1953 | 0.1178 | 32% (21–36%), 4/6 cells |
| Hardanger | 10 (0.16) | 0.188 | 0.3425 | 0.1118 | 0.0724 | 34% (17–37%), 6/6 cells |
| Hardanger | 16 (0.25) | 0.281 | 0.2686 | 0.0637 | 0.0380 | 28% (19–38%), 6/6 cells |
| Hardanger | 24 (0.38) | 0.406 | 0.1997 | 0.0381 | 0.0211 | 30% (24–38%), 6/6 cells |
| Hardanger | 32 (0.50) | 0.531 | 0.1403 | 0.0251 | 0.0128 | 31% (28–38%), 6/6 cells |
| HBTA NM | 3 (0.05) | 0.078 | 0.7961 | 0.1456 | 0.0580 | – |
| HBTA NM | 6 (0.09) | 0.125 | 0.7331 | 0.0626 | 0.0373 | 35% (35–35%), 1/4 cells |
| HBTA NM | 10 (0.16) | 0.188 | 0.6662 | 0.0419 | 0.0310 | 44% (36–49%), 4/4 cells |
| HBTA NM | 16 (0.25) | 0.281 | 0.5681 | 0.0322 | 0.0258 | 42% (37–45%), 4/4 cells |
| HBTA NM | 24 (0.38) | 0.406 | 0.4615 | 0.0275 | 0.0219 | 37% (34–42%), 4/4 cells |
| HBTA NM | 32 (0.50) | 0.531 | 0.3511 | 0.0246 | 0.0206 | 36% (33–43%), 4/4 cells |
| HBTA SM | 3 (0.05) | 0.078 | 0.9056 | 0.2140 | 0.0838 | – |
| HBTA SM | 6 (0.09) | 0.125 | 0.8387 | 0.0833 | 0.0446 | 33% (30–36%), 2/4 cells |
| HBTA SM | 10 (0.16) | 0.188 | 0.7684 | 0.0513 | 0.0344 | 41% (30–49%), 4/4 cells |
| HBTA SM | 16 (0.25) | 0.281 | 0.6726 | 0.0360 | 0.0284 | 45% (32–56%), 4/4 cells |
| HBTA SM | 24 (0.38) | 0.406 | 0.5491 | 0.0298 | 0.0202 | 39% (35–56%), 4/4 cells |
| HBTA SM | 32 (0.50) | 0.531 | 0.4297 | 0.0242 | 0.0168 | 37% (31–43%), 4/4 cells |
**Kết luận:** để đạt cùng sai số với lịch so le, lịch thiết kế cần ít năng lượng hơn khoảng **30% trên Hardanger** và **35–45% trên HBTA** (trung vị theo mẫu hỏng; nội suy log–log). Ở m = 3 không tính được vì lịch so le không xuống tới sai số đó trong khoảng năng lượng đã chạy. Lịch đồng bộ kém hơn rất xa ở mọi mức năng lượng.

**Ví dụ khôi phục (Fig. 6, `make_figures.py rec`):** H9 East, bản ghi bão Ole có phương sai lớn nhất, q = 0.25, c = 2; NMSE so le (trung vị 5 lần rút, seed 100–104) 0.080, thiết kế 0.035.
