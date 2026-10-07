# Figure captions

*Cập nhật 03/10/2026 sau khi sửa cách tính năng lượng. Hình vẽ bởi `feasibility/code/make_figures.py` (chạy: `python make_figures.py` cho Fig. 1, 3–7; Fig. 2 vẽ cùng Fig. 1). Mỗi hình có bản PNG 300 dpi và bản vector SVG (matplotlib không xuất được PDF trong venv hiện tại do lỗi nạp DLL fontTools; trên máy khác sẽ ra PDF).*

**Fig. 1** (`fig1_problem`). The problem. (a) Hardanger Bridge sensor layout with the eight sensors lost in Storm Nina. (b) A designed schedule for the twelve survivors at wake-up cost c = 2 and q = 0.25, shown over two periods of 64 samples: six survivors record (one of them continuously, so it never has to wake) and the rest sleep. Energy per period = samples + c × wake-ups.

**Fig. 2** (`fig2_schedule_families`). Schedule families at the same energy (192 samples per 64-sample period, c = 0), Hardanger vertical, Storm Nina outage. Synchronised: all survivors record the same window. Staggered: equal bursts with random phases. Designed: one burst per node, lengths and phases chosen by greedy reduction of r_cs. Free slots: the unconstrained design, which needs about ten times more wake-ups. The index r_cs and the number of wake-ups are given above each panel.

**Fig. 3** (`fig3_reconstruction_prior`). Choice of reconstruction prior. (a) Hardanger, random sampling with q = 0.25: median NMSE at the failed sensors for the space–time Gaussian estimator and four baselines. (b) HBTA damaged records, same damage states under broadband noise (circles) and sine sweep (squares): the space–time Gaussian estimator, CS-filled survivors with a noise-aware FIR filter, per-node CS with FIR, and the floor obtained when the survivors record continuously. The dotted line at NMSE = 1 is the error of predicting zero.

**Fig. 4** (`fig4_index_accuracy`). A priori index r_cs against realised NMSE on blind records. Hardanger (90 test cases, random and burst sampling): Spearman 0.99, realised/r_cs 0.85. HBTA burst schedules on damaged NM and SM records: Spearman 0.88, realised NMSE about 2.6 times r_cs (median). The index ranks schedules correctly in 277 of 280 schedule pairs.

**Fig. 5** (`fig5_schedules_c0`). Schedules at equal energy without wake-up cost (c = 0): median NMSE relative to the staggered schedule, with the median number of wake-ups per period (wk). Hardanger: 12 cells; HBTA: 8 cells per excitation.

**Fig. 6** (`fig6_wakeup_cost`). Effect of the wake-up cost. (a) Error of a rule divided by the error of the c-aware design: staggered schedule (solid) and naive concentration of the budget on k random survivors with the best k chosen on the test data (dashed). (b) Fraction of survivors the design keeps awake: it falls up to c = 8 and rises again at c = 32, where most awake survivors record continuously and pay no wake-up. (c) Median burst length of the design (solid) and the length predicted by the marginal-value rule L* = argmax g(L)/(L + c) (dashed): the rule ranks the lengths correctly but underestimates them.

**[Không dùng trong bài — bỏ 04/10, trùng Table 3b; giữ làm tài liệu phụ]** **Fig. 7** (`fig7_period`). Schedule period as a design variable: median NMSE of the staggered schedule with P = 64 divided by NMSE of the design with period P, for c = 0, 8 and 32. Hardanger P up to 512 samples (4.3 min); HBTA up to 256 samples (2.56 s). A period longer than the 64-sample estimation window brings no gain for the designed schedule.

---

## Ghi chú khi viết

- **Fig. 4, HBTA:** trên các lịch theo cụm (mục 10), NMSE thật / r_cs trung vị là **2.6×**, Spearman 0.88. Con số 4.7–7× trong dàn ý (mục 5.2) là của lấy mẫu ngẫu nhiên ở mục 3.2. Khi viết 5.2 cần tách rõ hai con số này hoặc thống nhất một cách nói ("đánh giá thấp 2.6–7× tuỳ kiểu lấy mẫu").
- **Fig. 1b** dùng c = 2 (giá trị thực tế ở 2 Hz khi nút ngủ sâu). Sau khi sửa: 6 nút thức, 5 lần đánh thức (H8 East ghi liên tục, không tốn lần nào), năng lượng 206 + 2 × 5 = 216 = E_ref.
- **Fig. 6b:** sau khi sửa, tỉ lệ nút thức ở c = 32 tăng lên 0.67 (trước là 0.46): đây là hiện tượng thật, không phải lỗi. Khi đánh thức rất đắt, lịch thiết kế cho các nút được chọn ghi liên tục (Hardanger 5–8/12, HBTA 21–36 nút).
- **Fig. 7, Hardanger c = 0, P = 512:** thiết kế kém hơn so le (0.74×), vì chu kỳ dài hơn cửa sổ ước lượng 64 mẫu làm nhiều cửa sổ thiếu dữ liệu.
