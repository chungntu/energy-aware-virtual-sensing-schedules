# Energy-aware space–time sampling schedules for virtual sensing with failed and battery-limited wireless sensors

*Running head: Space–time sampling schedules for virtual sensing*

*Bản làm việc duy nhất: `manuscript/latex/vs4.tex` (biên dịch ra `vs4.pdf`; tài liệu tham khảo `refs.bib`). Bản khung, dàn ý và các bản nháp .md cũ đã chuyển vào `un_use/`.*

## Mục đích của bài

Khi một mạng cảm biến không dây trên cầu vừa có cảm biến chết vừa phải tiết kiệm pin, bài đưa ra cách **quyết định trước** nút sống nào ghi, lúc nào, ghi bao lâu, sao cho tín hiệu ở các vị trí mất được dựng lại tốt nhất với cùng một lượng năng lượng. Cách làm chỉ dùng tương quan học từ dữ liệu lúc cầu còn lành.

*Aim (one sentence): to design, from healthy-data correlations alone, the sampling schedule of the surviving wireless sensors that best reconstructs the failed ones for a given energy budget, counting both samples and wake-ups.*

## Mục lục

**Abstract**

**1. Introduction**
*Mục đích: nêu hai ràng buộc cùng lúc (cảm biến chết, pin giới hạn), cách chọn duty cycle hiện nay, khoảng trống và đóng góp.*

**2. Related work**
*Mục đích: định vị bài so với bốn nhánh: năng lượng và duty cycling trong SHM không dây; compressive sampling và khôi phục dữ liệu; virtual sensing bằng GP/Kalman; lý thuyết chọn và lập lịch cảm biến (submodular, thiết kế thí nghiệm A-optimal).*

**3. Method**
*Mục đích: định nghĩa bài toán, bộ dựng lại tín hiệu, chỉ số r_cs và thuật toán thiết kế lịch.*
3.1. Problem and energy model
*Nút chết, nút sống, lịch lấy mẫu trong một chu kỳ; năng lượng = số mẫu + c × số lần đánh thức, c ≈ thời gian đánh thức × tần số lấy mẫu. Đóng góp thứ nhất.*
3.2. Minimum mean-square-error estimation and a priori error index
*Hiệp phương sai có trễ học từ dữ liệu lành; dựng lại nút chết bằng Gauss có điều kiện; nugget chọn bằng CV; định nghĩa r_cs. Công cụ, không mới (Kullaa 2010), viết ngắn khoảng 1 trang.*
3.3. Schedule design
*Tham lam giảm r_cs; một cụm mỗi nút; có tính chi phí đánh thức; chu kỳ như biến thiết kế; thiết kế lại khi có thêm nút chết. Phần mới chính.*

**4. Data and protocol**
*Mục đích: mô tả dữ liệu, kịch bản thử và cách so sánh, đủ để người đọc lặp lại thí nghiệm.*
4.1. Structures and data
*Hardanger (gió, 2 Hz, bão làm test mù) và HBTA (máy kích, 100 Hz, bản ghi lành để học; bản ghi hư hại NM và SM để test); cách chia dữ liệu huấn luyện và test.*
4.2. Test scenarios
*Mẫu mất cảm biến; ngân sách lấy mẫu q; chi phí đánh thức c lấy từ phần cứng (chi tiết ở Phụ lục B); chu kỳ lịch.*
4.3. Baselines and error metric
*Baseline công bằng cho 5.1 (FIR huấn luyện lại, Gauss tuần tự, CS thưa); lịch đồng bộ, so le và "gom ngây thơ" cho 5.3; NMSE ở nút chết.*

**5. Results**
*Mục đích: chứng minh bộ dựng lại phù hợp, rồi cho thấy lịch thiết kế tốt hơn lịch thông thường trong mọi điều kiện năng lượng.*
5.1. Reconstruction prior
*Chứng minh bộ dựng lại được chọn đúng (nền móng cho r_cs và phần thiết kế): Hardanger 90/90 ô, khoảng 3–5× so với baseline công bằng; HBTA hư hại: tốt hơn CS 19–109× khi rộng băng, ngang hoặc hơn khi quét sine.*
5.2. Accuracy of the a priori error index
*Chỉ số tính trước có tin được không: đúng thứ hạng (277/280 cặp lịch, Spearman khoảng 0.99) nhưng có thể lệch giá trị tuyệt đối (Hardanger: thật / r_cs ≈ 0.85; HBTA: đánh giá thấp 2.6× với lịch theo cụm, 4.7–7× với lấy mẫu ngẫu nhiên, do kích thích không dừng). Kết đoạn bằng nhận xét có tính tổng quát: thiết kế chỉ cần thứ hạng, nên một chỉ số sai về giá trị mà đúng về thứ hạng vẫn đủ.*
5.3. Schedule design under an energy budget
*Bằng chứng cho đóng góp chính: đồng bộ, so le và lịch thiết kế (1.35–1.54× khi c = 0); chi phí đánh thức c (1.6–2.9× ở c = 2–8, đến 17× ở c = 32, 84/84 ô); ablation "gom ngây thơ" (thiết kế vẫn hơn 1.1–2.2×); chu kỳ lịch (dài hơn cửa sổ không giúp gì). Kết mục bằng giải thích cơ chế "ít nút, cụm dài": mỗi lần đánh thức tốn c, còn mẫu sau trong cùng cụm mang ít thông tin mới vì tương quan thời gian (định lý giá trị biên; đúng thứ hạng độ dài cụm, Spearman 0.88, nhưng ngắn hơn thực tế khoảng 2.8× vì trùng lặp không gian). Khi c rất lớn, các nút được chọn ghi liên tục và lịch trở thành bài toán chọn nút luôn bật (mục 17, 19).*
5.4. Robustness to additional sensor failures
*Tính dùng được khi triển khai: lịch cũ vẫn tốt hơn so le ở 109/112 ô; chỉ thiết kế lại khi nút được ưu tiên chết.*

**6. Conclusions**
*Đoạn văn, không chia mục con: (1) kết quả chính; (2) quy tắc vận hành (lệch pha các nút; khi đánh thức tốn kém thì để r_cs chọn vài nút ghi cụm dài hoặc ghi liên tục; chu kỳ bằng cửa sổ ước lượng là đủ; chỉ thiết kế lại khi nút được ưu tiên chết; tính c từ datasheet); (3) giới hạn và hướng tiếp theo (nút ngủ sâu ở 100 Hz, c ≈ 90–200, ngoài dải đã thử; cửa sổ ước lượng cố định; độ lệch do hư hại không hiệu chỉnh được từ dữ liệu lành; lấy mẫu một phần mới được mô phỏng; hai kết cấu).*
*Không có mục Discussion riêng: các điểm đáng bàn đặt ở cuối 5.2 và 5.3. Phân tích quy luật (mục 17) cho kết quả đúng về hướng nhưng chưa đủ sạch để thành mục riêng.*

**References**

**Appendix A.** Combining compressive sensing with the Gaussian reconstructor
**Appendix B.** Wake-up times of sensor-node components
**Appendix C.** Fast greedy implementation

---

## Hình và bảng dự kiến

| Số | Nội dung | Mục bài |
|---|---|---|
| Fig. 1 | Sơ đồ bài toán: nút chết, nút sống ghi theo cụm, năng lượng = mẫu + c·đánh thức | 1, 3.1 |
| Fig. 2 | Các họ lịch trên trục thời gian × nút: đồng bộ, so le, cụm thiết kế, khe tự do | 3.3 |
| Fig. 3 | Tương quan và thưa: Hardanger (90 ô) và HBTA NM ↔ SM | 5.1 |
| Fig. 4 | r_cs tính trước so với NMSE thật: đúng thứ hạng (277/280), lệch mức trên HBTA | 5.2 |
| Fig. 5 | NMSE theo lịch, kèm số lần đánh thức | 5.3 |
| Fig. 6 | Lợi ích theo c, và ablation "gom vào ít nút" | 5.3 |
| ~~Fig. 7~~ | Bỏ (04/10): trùng với Table 3b; kết quả chu kỳ trình bày bằng Table 3b và một câu trong 5.3. File `fig7_period` giữ lại phòng khi phản biện hỏi | – |
| Table 1 | Hai kết cấu, dữ liệu, mẫu mất, ngân sách | 4.1–4.2 |
| Table 2 | Thời gian đánh thức từ datasheet và c tương ứng | 4.2, App. B |
| Table 3 | Tổng hợp lợi ích (mọi c, mọi chu kỳ, hai kết cấu) | 5.3 |
| Table 4 | Độ bền khi mất thêm nút: lịch cũ, thiết kế lại, so le | 5.4 |
| Table B1 | Thời gian đánh thức từng khâu của nút (datasheet) | App. B |

## Nguồn số liệu cho từng mục

Số "mục" là mục trong `FEASIBILITY_TEST.md`; kết quả ở `feasibility/results/`, mã ở `feasibility/code/`.

| Mục bài | Mục FEASIBILITY_TEST | File kết quả chính |
|---|---|---|
| 3.2 (nugget, r_cs) | 1, 2, 3.2, 7 | `cv_nugget_*_group.json`, `verify_nugget_*.json` |
| 4 (c từ phần cứng), App. B | 15 | bảng trong mục 15 |
| 5.1 | 2, 3, 7, 8.3, 9 | `hardanger_summary.md`, `nmsm_summary.md` |
| 5.2 | 2 (Spearman, NMSE/r_cs), 3.2 (HBTA 4.7–7×), 10.1 (277/280) | `hardanger_summary.md`, `hbta_summary_q*.md`, `burst_design_summary.md` |
| 5.3 | 5b, 10, 11, 12 | `burst_design_summary.md`, `wake_cost_summary.md`, `wake_consolidation_summary.md`, `period_summary.md` |
| 5.4 | 14 | `robustness_summary.md` |
| 6 (giới hạn) | 3.2, 8, 12, 15 | (tổng hợp) |
| App. A | 8 | `hybrid_summary.md`, `ridge_ablation_summary.md`, `healthy_check_summary.md` |
| App. C | 12 (ghi chú triển khai) | `period_design.py` |
| 1 | (tổng hợp) | bản nháp `manuscript/01_introduction.md` |
| 2 | (tra văn liệu 03/10) | `LITERATURE_related_work.md`; bản nháp `manuscript/02_related_work.md` |

## Mức sẵn sàng để viết (cập nhật 03/10/2026, 21:30)

| Mục | Sẵn sàng? | Còn thiếu |
|---|---|---|
| 1. Introduction | Có (có bản nháp, chưa duyệt; số c ≥ 8 đã cập nhật 03/10) | Sửa tham chiếu số mục theo mục lục cuối |
| 2. Related work | Có (văn liệu đã tra, có bản nháp, chưa duyệt; trích dẫn đã kiểm 03/10, `CITATION_CHECK.md`) | Còn mở: chọn đúng bài Tzoumas 2017; toàn văn Yang & Nagarajaiah 2016 |
| 3. Method | **Đã viết bản nháp** (`manuscript/03_method.md`) | Chờ duyệt |
| 4. Data and protocol | **Đã viết bản nháp** (`manuscript/04_data_protocol.md`) | Chờ duyệt |
| 5.1 Reconstruction prior | Có | |
| 5.2 Accuracy of the index | Có | |
| 5.3 Schedule design | Có (chạy lại sau khi sửa cách tính năng lượng xong 03/10; FEASIBILITY_TEST mục 19) | |
| 5.4 Robustness | Có (chạy lại c = 8 xong 03/10) | |
| 6. Conclusions | Có | |
| Hình và bảng | **Đã vẽ, đã cập nhật** (03/10): `manuscript/figures/` (chú thích ở `captions.md`), `manuscript/tables/tables.md` | Chạy lại `make_figures.py` và `make_tables.py` nếu số liệu đổi |
| Phụ lục A–C | Có | |

## Các tựa khác đã cân nhắc

- *Wake-up-aware duty-cycle design for virtual sensing under sensor loss*
- *A priori design of energy-constrained duty cycles for virtual sensing in wireless structural monitoring*
- *Space–time sampling design for virtual sensing under sensor loss and limited battery*
- *Correlation-based duty cycling of surviving sensors for virtual sensing in wireless bridge monitoring*

Đã bỏ: dạng câu hỏi "Which surviving sensors should wake up, and when? …", và tựa gốc "Compressive Virtual Sensing When Surviving Sensors Record Only Part of the Time: Correlation versus Frequency Sparsity" (lý do ở `FEASIBILITY_TEST.md` mục 13).
