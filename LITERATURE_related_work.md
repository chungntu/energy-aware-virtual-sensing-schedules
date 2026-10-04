# Văn liệu cho mục Related Work (VS4)

Tra ngày 03/10/2026 bằng ba agent song song (WebSearch/WebFetch). Ký hiệu: **[V]** = đã kiểm chi tiết trích dẫn trên Crossref, trang nhà xuất bản, JMLR, NeurIPS, ACM, arXiv hoặc PMC; **[S]** = chỉ thấy trong đoạn trích kết quả tìm kiếm, **phải kiểm lại bằng thư viện trước khi trích**. Không có quyền truy cập Scopus hoặc Web of Science, nên kết luận "không tìm thấy" chỉ là chưa tìm thấy, chưa phải chứng minh là không có.

**Trạng thái:** cả ba nhánh xong (A: SHM không dây và năng lượng; B–C: virtual sensing, khôi phục dữ liệu, statistical CS; D: lý thuyết chọn và lập lịch cảm biến). Bản nháp mục 2. Related work: `manuscript/02_related_work.md`. Tổng hợp kiểm độ mới và danh sách cần kiểm ở cuối file.

---

## Nhánh D. Lý thuyết chọn và lập lịch cảm biến

### D1. Tham lam và submodular

| # | Trích dẫn | DOI / URL | KT | Đóng góp | Liên hệ với VS4 |
|---|---|---|---|---|---|
| 1 | Nemhauser, Wolsey, Fisher (1978). An analysis of approximations for maximizing submodular set functions—I. *Math. Programming* 14(1):265–294 | 10.1007/BF01588971 | V | Tham lam đạt ≥ (1 − 1/e) tối ưu với hàm submodular đơn điệu | Bảo đảm chuẩn; tiêu chí vết của VS4 chỉ thoả gần đúng (xem 5, 6, 13) |
| 2 | Krause, Singh, Guestrin (2008). Near-optimal sensor placements in Gaussian processes: theory, efficient algorithms and empirical studies. *JMLR* 9:235–284 | jmlr.org/papers/v9/krause08a.html | V | Đặt cảm biến tối đa thông tin tương hỗ trong GP; NP-khó; tham lam (1 − 1/e) với lazy evaluation | Cùng ý tưởng điều kiện hoá GP; VS4 chọn mẫu không gian × thời gian của nút sống theo tiêu chí vết, có chi phí đánh thức |
| 3 | Krause, Guestrin (2005). Near-optimal nonmyopic value of information in graphical models. *UAI 2005*, 324–331 | arXiv:1207.1394 | V | Bảo đảm (1 − 1/e − ε) cho chọn quan sát không cận thị | Lịch VS4 thiết kế trước, nên không cận thị theo nghĩa này |
| 4 | Das, Kempe (2011). Submodular meets spectral. *ICML 2011*, 1057–1064 | arXiv:1102.3975 | V | Tỉ số submodular: giải thích vì sao tham lam giảm phương sai vẫn tốt khi biến tương quan | Bài toán LMMSE dựng lại nút mất đúng là trường hợp hồi quy này |
| 5 | Chamon, Ribeiro (2017). Approximate supermodularity bounds for experimental design. *NeurIPS 30* | proceedings.neurips.cc/paper/2017/hash/0d9095b0d6bbe98ea0c9c02b11b59ee3 | V (chưa kiểm số trang) | Tiêu chí A-optimal (vết hiệp phương sai sai số) không supermodular nhưng gần đúng; tham lam tiến tới (1 − 1/e) khi SNR thấp | **Biện minh trực tiếp nhất** cho tham lam giảm vết (r_cs). Hiệp phương sai lành của VS4 có SNR cao nên cận có thể lỏng |
| 6 | Chamon, Ribeiro (2018). Greedy sampling of graph signals. *IEEE TSP* 66(1):34–47 | 10.1109/TSP.2017.2755586 | V | MSE nội suy trên nút không lấy mẫu gần supermodular, nên lấy mẫu tham lam có bảo đảm | Gần nhất về cấu trúc (chọn ô quan sát để giảm LMMSE ở ô không quan sát); VS4 thêm thời gian, cụm và năng lượng |
| 7 | Hashemi, Ghasemi, Vikalo, Topcu (2021). Randomized greedy sensor selection: leveraging weak submodularity. *IEEE TAC* 66(1):199–212 | 10.1109/TAC.2020.2980924 | V | MMSE yếu-submodular; tham lam ngẫu nhiên có bảo đảm | Cách mở rộng quy mô, thay cho lazy evaluation |

### D2. Chọn cảm biến bằng tối ưu lồi và thưa

| # | Trích dẫn | DOI | KT | Đóng góp | Liên hệ với VS4 |
|---|---|---|---|---|---|
| 8 | Joshi, Boyd (2009). Sensor selection via convex optimization. *IEEE TSP* 57(2):451–462 | 10.1109/TSP.2008.2007095 | V | Nới lỏng Boolean cộng tìm kiếm cục bộ, cho cả cận tối ưu | Có thể dùng để kiểm chứng lịch tham lam của VS4 |
| 9 | Shamaiah, Banerjee, Vikalo (2010). Greedy sensor selection: leveraging submodularity. *49th IEEE CDC*, 2572–2577 | 10.1109/CDC.2010.5717225 | V | log-det (D-optimal) submodular; tham lam tốt hơn nới lỏng lồi | VS4 dùng vết (A-optimal), không có tính chất chính xác này |
| 10 | Liu, Chepuri, Fardad, Maşazade, Leus, Varshney (2016). Sensor selection for estimation with correlated measurement noise. *IEEE TSP* 64(13):3509–3522 | 10.1109/TSP.2016.2550005 | V | Tối thiểu vết của nghịch đảo thông tin Fisher Bayes với ràng buộc năng lượng, nhiễu tương quan bất kỳ | Cùng tiêu chí vết; không có thời gian, không có cảm biến hỏng |
| 10b | Chepuri, Leus (2015). Sparsity-promoting sensor selection for non-linear measurement models. *IEEE TSP* 63(3):684–698 | 10.1109/TSP.2014.2379662 | V | Chọn cảm biến bằng thưa hoá | (tham khảo) |

### D3. Lập lịch theo thời gian

| # | Trích dẫn | DOI | KT | Đóng góp | Liên hệ với VS4 |
|---|---|---|---|---|---|
| 11 | Gupta, Chung, Hassibi, Murray (2006). On a stochastic sensor selection algorithm with applications in sensor scheduling and sensor coverage. *Automatica* 42(2):251–260 | 10.1016/j.automatica.2005.09.016 | V | Lịch ngẫu nhiên tối thiểu hiệp phương sai sai số kỳ vọng | Lịch VS4 tất định, tuần hoàn, có cấu trúc cụm |
| 12 | Vitus, Zhang, Abate, Hu, Tomlin (2012). On efficient sensor scheduling for linear dynamical systems. *Automatica* 48(10):2482–2493 | 10.1016/j.automatica.2012.06.092 | V | Tìm kiếm cây có tỉa cho lập lịch Kalman | VS4 không cần mô hình không gian trạng thái; dùng hiệp phương sai không gian × thời gian học từ dữ liệu |
| 13 | Jawaid, Smith (2015). Submodularity and greedy algorithms in sensor scheduling for linear dynamical systems. *Automatica* 61:282–288 | 10.1016/j.automatica.2015.08.022 | V | Các thước đo sai số phổ biến, gồm vết, **không** submodular nói chung (bác một khẳng định trước đó) | Củng cố việc VS4 chỉ dựa vào bảo đảm gần đúng |
| 14 | Liu, Fardad, Maşazade, Varshney (2014). Optimal periodic sensor scheduling in networks of dynamical systems. *IEEE TSP* 62(12):3055–3068. Bản hội nghị: *GlobalSIP 2013*, 137–140 | 10.1109/TSP.2014.2320455; 10.1109/GlobalSIP.2013.6736834 | V | Lịch tuần hoàn với giới hạn số lần kích hoạt mỗi cảm biến mỗi chu kỳ (thưa/ADMM); ví dụ trường khuếch tán | **Tiền lệ lịch tuần hoàn gần nhất**, nhưng năng lượng chỉ đếm số kích hoạt: không có chi phí đánh thức, không có cụm, không có cảm biến hỏng |
| 15 | Krause, Rajagopal, Gupta, Guestrin (2011). Simultaneous optimization of sensor placements and balanced schedules. *IEEE TAC* 56(10):2390–2405. Bản IPSN 2009, 181–192 | 10.1109/TAC.2011.2164010 | V | ESPASS: đặt cảm biến và quyết định lúc kích hoạt để dự đoán ở vị trí không đo, dưới giới hạn tuổi thọ, có bảo đảm hằng số | **Gần nhất về tổng thể.** VS4 khác: dựng lại cảm biến đã hỏng, dùng tương quan thời gian, tính phí đánh thức, kiểm trên dữ liệu cầu thật |
| 16 | Chamon, Amice, Ribeiro (2022). Approximately supermodular scheduling subject to matroid constraints. *IEEE TAC* 67(3):1384–1396 | 10.1109/TAC.2021.3071024 | V | Bảo đảm tham lam cho lập lịch trên giao các matroid | Ngân sách theo nút là partition matroid, nhưng ràng buộc cụm liên tục và số hạng đánh thức thì không; các biến thể của VS4 nằm ngoài bảo đảm này |
| 17 | Leskovec, Krause, Guestrin, Faloutsos, VanBriesen, Glance (2007). Cost-effective outbreak detection in networks. *KDD 2007*, 420–429 | 10.1145/1281192.1281239 | V | CELF: lazy greedy theo lợi/chi phí với chi phí không đều, có bảo đảm hằng số | Ratio greedy + lazy của VS4 dựa trên ý này; chi phí VS4 không cộng tính (một lần đánh thức dùng chung cho cả cụm), nên cần nhìn trước theo khối |

### D4. Truy vấn có tính năng lượng và chi phí chuyển trạng thái

| # | Trích dẫn | DOI | KT | Đóng góp | Liên hệ với VS4 |
|---|---|---|---|---|---|
| 18 | Zhao, Shin, Reich (2002). Information-driven dynamic sensor collaboration. *IEEE Signal Process. Mag.* 19(2):61–72. Ertin, Fisher, Potter (2003). Maximum mutual information principle for dynamic sensor query problems. *IPSN 2003*, LNCS, 405–416 | 10.1109/79.985685; 10.1007/3-540-36978-3_27 | V (số tập LNCS chưa kiểm) | Chọn cảm biến trực tuyến, cận thị, cân thông tin với chi phí cho bài toán theo dõi mục tiêu | VS4 thiết kế ngoại tuyến, tuần hoàn |
| 19 | Wang, Liu, Das (2010). Energy-efficient data gathering in wireless sensor networks with asynchronous sampling. *ACM TOSN* 6(3) | 10.1145/1754414.1754418 | V metadata, S nội dung | Lệch thời điểm lấy mẫu giữa các nút để tối đa entropy Gauss chung | Tương tự bước tinh chỉnh pha của VS4, nhưng VS4 dùng MSE ở kênh mất |
| 20 | Baras, Bensoussan (1989). Optimal sensor scheduling in nonlinear filtering of diffusion processes. *SIAM J. Control Optim.* 27:786–813. Sinha, Chandrakasan (2001). Dynamic power management in wireless sensor networks. *IEEE Des. Test Comput.* 18(2):62–74 | 10.1137/0327042; 10.1109/54.914626 | V (số kỳ của Baras chưa thống nhất) | Phạt sai số, chi phí chuyển lịch và chi phí vận hành; chi phí chuyển ngủ → thức là chi phí năng lượng và trễ thật | Số hạng c × số lần đánh thức của VS4 là dạng rời rạc của chi phí chuyển trạng thái |

### D5. Tổng quan

| # | Trích dẫn | DOI | KT | Liên hệ với VS4 |
|---|---|---|---|---|
| 21 | Chaloner, Verdinelli (1995). Bayesian experimental design: a review. *Stat. Sci.* 10(3):273–304. Huan, Jagalur, Marzouk (2024). Optimal experimental design: formulations and computations. *Acta Numerica* 33:715–840 | 10.1214/ss/1177009939; 10.1017/S0962492924000023 | V | r_cs là tiêu chí A-optimal Bayes chuẩn hoá (vết hậu nghiệm kỳ vọng) |

### D6. Ưu tiên thấp (đã kiểm trên Crossref trừ khi ghi chú)

- Krause, McMahan, Guestrin, Gupta. Robust submodular observation selection. *JMLR* 9:2761–2801 (2008). Chọn bền với cảm biến hỏng. **[S]**
- Mo, Ambrosino, Sinopoli. *Automatica* 47(7):1330–1338 (2011). 10.1016/j.automatica.2011.02.001
- Rusu, Thompson, Robertson. *IEEE TSP* 66(2):528–539 (2018). 10.1109/TSP.2017.2773429. Ngân sách năng lượng mỗi cảm biến qua T chu kỳ.
- Chen, Wassell. *IEEE TSP* 64(9):2314–2323 (2016). 10.1109/TSP.2016.2521608
- Kho, Rogers, Jennings. GP-based adaptive sampling. *ACM TOSN* 5(3) (2009). 10.1145/1525856.1525857
- Ranieri, Chebira, Vetterli. *IEEE TSP* 62(5):1135–1146 (2014). 10.1109/TSP.2014.2299518
- Ercan, Papadimitriou. Sensor placement for virtual sensing. *Sensors* 21(10):3400 (2021). 10.3390/s21103400. Chỉ đặt vị trí, không lập lịch.
- Tzoumas et al. Resilient submodular maximization. CDC 2017. **[S]**

### D7. Kiểm tra độ mới

Agent **không tìm thấy** bài nào thiết kế lịch duty cycle của nút sống để dựng lại nút đã hỏng (virtual sensing). Các bài gần nhất:
- **Krause et al. 2011 (ESPASS):** lịch kích hoạt để dự đoán ở vị trí không đo; không có cảm biến hỏng, không có phí đánh thức, không có cụm theo thời gian.
- **Liu et al. 2013/2014:** lịch tuần hoàn cho ước lượng trường; năng lượng chỉ đếm số kích hoạt.
- **Wang, Liu, Das 2010:** tối ưu độ lệch pha với tiêu chí entropy.
- **Chọn bền hoặc chịu lỗi (Krause 2008 Robust; Tzoumas 2017):** lường trước hỏng hóc có thể xảy ra, không thiết kế lại sau khi hỏng đã biết.
- **Ercan & Papadimitriou 2021:** chỉ đặt vị trí cho virtual sensing, không lập lịch.

Tìm trong văn liệu SHM chỉ thấy các phương pháp dựng lại (CS, frame analysis, học sâu), không thấy thiết kế lịch.

### D8. Tám tài liệu ưu tiên cho Related Work

1. Chamon & Ribeiro 2017
2. Krause, Singh, Guestrin 2008
3. Krause, Rajagopal, Gupta, Guestrin 2011
4. Liu, Fardad, Maşazade, Varshney 2014
5. Chamon & Ribeiro 2018
6. Leskovec et al. 2007
7. Joshi & Boyd 2009
8. Chaloner & Verdinelli 1995

Dự phòng: Jawaid & Smith 2015; Das & Kempe 2011.

### D9. Đoạn định vị (bản nháp tiếng Anh, khoảng 130 từ)

> Choosing measurements to minimise posterior uncertainty is Bayesian experimental design [Chaloner & Verdinelli 1995]; the index r_cs is a normalised A-optimal (trace) criterion. Greedy selection is near-optimal for submodular criteria such as Gaussian-process mutual information [Nemhauser et al. 1978; Krause et al. 2008]. The trace is not submodular [Jawaid & Smith 2015], but its approximate supermodularity still bounds greedy designs [Chamon & Ribeiro 2017, 2018]. Sensor scheduling extends selection over time, through stochastic, tree-search and periodic schedules for Kalman filtering [Gupta et al. 2006; Vitus et al. 2012; Liu et al. 2014] and joint placement and scheduling in battery-limited networks [Krause et al. 2011]. These works count activations only and assume an intact network. Here, periodic burst-structured duty cycles of the surviving nodes are designed to reconstruct the failed ones, under an energy model with an explicit wake-up cost, and validated on two bridges.

### D10. Chưa kiểm được

- Số trang của Chamon & Ribeiro 2017.
- Số tập LNCS của Ertin et al. 2003.
- Số kỳ của Baras & Bensoussan 1989 (Crossref ghi số 4, trang tác giả ghi số 2).
- Nội dung Wang, Liu, Das 2010 và mô hình chi phí của Chen & Wassell 2016 (chỉ có đoạn trích).
- Cách ESPASS gán cảm biến vào khe thời gian (chỉ đọc tóm tắt).
- Chi tiết Krause 2008 Robust (JMLR) và Tzoumas 2017.
- Tính đầy đủ của phép kiểm độ mới.

---

## Nhánh A. Năng lượng, duty cycling và compressive sampling trong SHM không dây

Ký hiệu riêng cho nhánh này: **V** = metadata đã kiểm qua Crossref hoặc trang nhà xuất bản; **V+** = đã đọc thêm toàn văn hoặc tóm tắt trên trang nhà xuất bản, PMC hoặc kho lưu trữ; **S** = chỉ thấy trong đoạn trích tìm kiếm.

**Năm lỗi trích dẫn agent phát hiện trong danh sách mình đưa (đã sửa trong bảng dưới):**
- Bao 2011: tác giả là Bao, Beck & Li, không phải Bao, Li, Sun, Yu & Ou.
- Ostachowicz 2019: bài tổng quan đăng trên *Structural Health Monitoring*, không phải MSSP.
- Fu 2021: bài có 6 tác giả, nên trích là Fu et al., không phải "Fu & Spencer".
- Abdulkarem: trực tuyến 2019, số in 2020.
- Klis & Chatzi: trực tuyến 2016, số in 2017.

### A1. Tổng quan

| # | Trích dẫn | DOI | KT | Đóng góp | Liên hệ với VS4 |
|---|---|---|---|---|---|
| A1 | Lynch J.P., Loh K.J. (2006). A summary review of wireless sensors and sensor networks for structural health monitoring. *Shock Vib. Dig.* 38(2):91–128 | 10.1177/0583102406061499 | V | Tổng quan nền tảng về phần cứng SHM không dây, giới hạn năng lượng và xử lý trên nút | Mô hình năng lượng và chi phí đánh thức của VS4 dựa trên bối cảnh này |
| A2 | Spencer B.F. Jr, Park J.-W., Mechitov K.A., Jo H., Agha G. (2017). Next generation wireless smart sensors toward sustainable civil infrastructure. *Procedia Eng.* 171:5–13 | 10.1016/j.proeng.2017.01.304 | V (chỉ metadata) | Mô tả thế hệ cảm biến Xnode | Bối cảnh phần cứng cho các chi phí Xnode dùng trong VS4 |
| A3 | Noel A.B., Abdaoui A., Elfouly T., Ahmed M.H., Badawy A., Shehata M.S. (2017). Structural health monitoring using wireless sensor networks: a comprehensive survey. *IEEE Commun. Surv. Tut.* 19(3):1403–1423 | 10.1109/COMST.2017.2691551 | V | Góc nhìn mạng: đồng bộ thời gian, bố trí, xử lý dữ liệu | Nối văn liệu truyền thông với SHM |
| A4 | Abdulkarem M., Samsudin K., Rokhani F.Z., Rasid M.F.A. (2020). Wireless sensor network for structural health monitoring: a contemporary review of technologies, challenges, and future direction. *Struct. Health Monit.* 19(3):693–735 | 10.1177/1475921719854528 | V | Kiến trúc nút và nền tảng | Tổng quan gần đây để trích "năng lượng là thách thức mở" |

### A2. Năng lượng, lấy mẫu thích nghi và lấy mẫu theo nhu cầu

| # | Trích dẫn | DOI | KT | Đóng góp | Liên hệ với VS4 |
|---|---|---|---|---|---|
| A5 | Park G., Rosing T., Todd M.D., Farrar C.R., Hodgkiss W. (2008). Energy harvesting for structural health monitoring sensor networks. *J. Infrastruct. Syst.* 14(1):64–79 | 10.1061/(ASCE)1076-0342(2008)14:1(64) | V | Tổng quan thu năng lượng và quản lý công suất cho nút SHM | VS4 giảm tiêu thụ chứ không thêm nguồn; hai hướng bổ sung nhau |
| A6 | Alippi C., Anastasi G., Di Francesco M., Roveri M. (2010). An adaptive sampling algorithm for effective energy management in wireless sensor networks with energy-hungry sensors. *IEEE TIM* 59(2):335–344 | 10.1109/TIM.2009.2023818 | V+ | Ước lượng tần số lấy mẫu cần thiết trực tuyến bằng kiểm định CUSUM cải tiến; giảm tới 79 % số mẫu trong một ứng dụng quan trắc tuyết | Thích nghi từng nút và theo phản ứng; VS4 thiết kế trước lịch cho nhiều nút |
| A7 | Bhuiyan M.Z.A., Wu J., Wang G., Wang T., Hassan M.M. (2017). e-Sampling: event-sensitive autonomous adaptive sensing and low-cost monitoring in networked sensing systems. *ACM TAAS* 12(1):1–29 | 10.1145/2994150 | V | Mỗi nút chuyển giữa tần số lấy mẫu cao và thấp theo nội dung tần số | Phát hiện sự kiện, không dựng lại kênh mất |
| A8 | Fu Y., Hoang T., Mechitov K., Kim J.R., Zhang D., Spencer B.F. Jr (2018). Sudden event monitoring of civil infrastructure using demand-based wireless smart sensors. *Sensors* 18(12):4480 | 10.3390/s18124480 | V+ | Gia tốc kế ADXL362 làm trigger đánh thức Xnode; Xnode cần **0.92 s để khởi tạo**; 365 µA khi chờ, khoảng 170 mA khi đo | Nguồn chính cho chi phí đánh thức c |
| A9 | Nishat T.A.H., Jeong J.-H., Jo H., Xia S., Liu J. (2025). Reinforcement learning for adaptive battery management of structural health monitoring IoT sensor network. *Appl. Energy* 390:125731 | 10.1016/j.apenergy.2025.125731 | V metadata, S nội dung | Tác tử học tăng cường chọn nút chạy ở mỗi chu kỳ duty trên mạng mô phỏng cầu dây văng, để cân bằng hao mòn pin mà vẫn giữ chất lượng dịch vụ SHM | **Bộ lập lịch duty cycle gần nhất trong SHM**, nhưng mục tiêu là hao mòn pin, không phải sai số ở cảm biến mất |

### A3. Đồng bộ thời gian và chi phí đánh thức

| # | Trích dẫn | DOI | KT | Đóng góp | Liên hệ với VS4 |
|---|---|---|---|---|---|
| A10 | Nagayama T., Spencer B.F. Jr (2007). Structural health monitoring using smart sensors. NSEL Report No. 1, University of Illinois (IDEALS item 3728) | | S (toàn văn bị chặn) | Phương pháp hai giai đoạn (FTSP + lấy mẫu lại) dùng trong ISHMP trên Imote2 | Nguồn gốc của con số 30 s |
| A11 | Li J., Mechitov K.A., Kim R.E., Spencer B.F. Jr (2016). Efficient time synchronization for structural health monitoring using wireless smart sensor networks. *SCHM* 23(3):470–486 | 10.1002/stc.1782 | V+ (đã đọc toàn văn) | **Xác nhận con số 30 s qua nguồn thứ cấp:** mô tả phương pháp Nagayama & Spencer dùng 30 s phát beacon trước khi đo; trên mạng cầu Jindo việc tái đồng bộ mất 30 s để thu gói beacon. Drift đồng hồ Imote2 khoảng 50 µs/s (khoảng 20 ms sai sau 400 s đo). Phương pháp của họ rút ngắn thời gian chờ và giữ sai số < 50 µs | Nguồn cho cận trên của c |
| A12 | Fu Y., Mechitov K., Hoang T., Kim J.R., Memon S.A., Spencer B.F. Jr (2021). Efficient and high-precision time synchronization for wireless monitoring of civil infrastructure subjected to sudden events. *SCHM* 28(1):e2643 | 10.1002/stc.2643 | V (metadata, tóm tắt) | Chiến lược đồng bộ hai giai đoạn làm mốc, thêm chiến lược sau sự kiện và thời gian thực; sai số < 20 µs | **Con số "< 1 s" trước khi đo chưa xác nhận**; nên viết "rút ngắn đáng kể" |
| A13 | Veluthedath Shajihan S.A., Chow R., Mechitov K., Fu Y., Hoang T., Spencer B.F. Jr (2020). Development of synchronized high-sensitivity wireless accelerometer for structural health monitoring. *Sensors* 20(15):4169 | 10.3390/s20154169 | V+ (đã đọc toàn văn) | **Nguồn cho Epson M-A352: 900 ms từ tắt nguồn, 16 ms từ sleep.** Xnode với M-A352 tiêu 180 mA. Đồng bộ của Fu được mô tả là hai lượt đồng bộ điểm (trước và sau khi đo) | Nguồn cho t_đánh_thức ở chế độ ngủ nhẹ. Dòng sleep: agent đọc 1.3 mA, lần đọc trước của mình là 1.1 mA; cần kiểm lại |

### A4. Lấy mẫu nén và lấy mẫu dưới Nyquist trên nút

| # | Trích dẫn | DOI | KT | Đóng góp | Liên hệ với VS4 |
|---|---|---|---|---|---|
| A14 | Bao Y., Beck J.L., Li H. (2011). Compressive sampling for accelerometer signals in structural health monitoring. *Struct. Health Monit.* 10(3):235–246 | 10.1177/1475921710373287 | V+ (tóm tắt) | Trên gia tốc cầu, tỉ số nén thấp vì dữ liệu "không thưa tự nhiên" trong các cơ sở đã chọn | Ủng hộ kết quả của VS4 rằng DCT-OMP từng nút yếu |
| A15 | Mascarenas D., Cattaneo A., Theiler J., Farrar C. (2013). Compressed sensing techniques for detecting damage in structures. *Struct. Health Monit.* 12(4):325–338 | 10.1177/1475921713486164 | V metadata; nội dung từ bản IWSHM 2011 | Bộ cảm biến nén số cài trên vi điều khiển | |
| A16 | O'Connor S.M., Lynch J.P., Gilbert A.C. (2014). Compressed sensing embedded in an operational wireless sensor network to achieve energy efficiency in long-term monitoring applications. *Smart Mater. Struct.* 23(8):085014 | 10.1088/0964-1726/23/8/085014 | V metadata, S nội dung | Báo cáo giảm 10–60 % tổng năng lượng cho mạng 10–100 nút (số liệu từ đoạn trích) | **Baseline CS trên nút chính**, nhưng tính năng lượng theo mẫu, không có phí đánh thức |
| A17 | Zou Z., Bao Y., Li H., Spencer B.F., Ou J. (2015). Embedding compressive sensing-based data loss recovery algorithm into wireless smart sensors for structural health monitoring. *IEEE Sensors J.* 15(2):797–808 | 10.1109/JSEN.2014.2353032 | V | Khôi phục mất gói dưới 20 % ngay trên nút | Khôi phục mẫu thiếu của nút còn chạy; VS4 dựng lại cả nút đã hỏng |
| A18 | Yang Y., Nagarajaiah S. (2015). Output-only modal identification by compressed sensing: non-uniform low-rate random sampling. *MSSP* 56–57:15–34 | 10.1016/j.ymssp.2014.10.015 | V | Nhận dạng modal từ lấy mẫu ngẫu nhiên tần số thấp | (tham khảo) |
| A19 | Klis R., Chatzi E.N. (2017). Vibration monitoring via spectro-temporal compressive sensing for wireless sensor networks. *Struct. Infrastruct. Eng.* 13(1):195–209 | 10.1080/15732479.2016.1198395 | V | Lấy mẫu ngẫu nhiên dưới Nyquist, dẫn hướng bằng hiểu biết trước về phổ | Prior phổ cho từng nút; VS4 dùng prior Gauss không gian × thời gian giữa các nút |
| A20 | Gkoktsi K., Giaralis A. (2017). Assessment of sub-Nyquist deterministic and random data sampling techniques for operational modal analysis. *Struct. Health Monit.* 16(5):630–646. Bài tiếp: Gkoktsi K. et al. (2019). *Front. Built Environ.* 5:111 | 10.1177/1475921717725029; 10.3389/fbuil.2019.00111 | V; bài 2019 V+ | So sánh CS với lấy mẫu mù phổ công suất multi-coset. Bài 2019 báo tuổi thọ pin tăng hơn 8× ở tỉ số nén 11 %. Mẫu multi-coset đặt trước và giống nhau trên mọi nút | **Thiết kế dưới Nyquist tất định gần nhất**, nhưng không so le giữa các nút và không nhắm kênh mất |
| A21 | Wang Z., Sun S., Li Y., Yue Z., Ding Y. (2023). Distributed compressive sensing for wireless signal transmission in structural health monitoring: an adaptive hierarchical Bayesian model-based approach. *Sensors* 23(12):5661 | 10.3390/s23125661 | V+ (tóm tắt) | Khôi phục thưa chung nhiều kênh với prior Laplace | Liên quan tới baseline SOMP của VS4 |
| A22 | Brunelli D., Caione C. (2015). Sparse recovery optimization in wireless sensor networks with a sub-Nyquist sampling rate. *Sensors* 15(7):16654–16673 | 10.3390/s150716654 | V+ | Mô hình năng lượng E = ngủ + **khởi động** + lấy mẫu + truyền, khởi động tính cho mỗi lần lấy mẫu; ứng dụng quan trắc môi trường | **Tiền lệ cho số hạng đánh thức** trong tính năng lượng của CS (ngoài SHM) |
| A23 | Chen W., Wassell I.J. (2016). Optimized node selection for compressive sleeping wireless sensor networks. *IEEE TVT* 65(2):827–836 | 10.1109/TVT.2015.2400635 | V | Chọn nút hoạt động bằng nới lỏng lồi, dựa vào kết quả dựng lại trước | WSN tổng quát, không SHM, không phí đánh thức |

### A5. Bố trí cảm biến và chịu lỗi

| # | Trích dẫn | DOI | KT | Ghi chú |
|---|---|---|---|---|
| A24 | Kammer D.C. (1991). Sensor placement for on-orbit modal identification and correlation of large space structures. *J. Guid. Control Dyn.* 14(2):251–259 | 10.2514/3.20635 | V | Phương pháp Effective Independence (EfI) |
| A25 | Papadimitriou C. (2004). Optimal sensor placement methodology for parametric identification of structural systems. *J. Sound Vib.* 278(4–5):923–947 | 10.1016/j.jsv.2003.10.063 | V | Bố trí theo entropy thông tin |
| A26 | Ostachowicz W., Soman R., Malinowski P. (2019). Optimization of sensor placement for structural health monitoring: a review. *Struct. Health Monit.* 18(3):963–988 | 10.1177/1475921719825601 | V | Tổng quan bố trí cảm biến |
| A27 | Ercan T., Papadimitriou C. (2021) | 10.3390/s21103400 | V | (đã có ở B1, mục 9) Chỉ số thông tin tiên nghiệm cho virtual sensing, chỉ theo không gian |
| A28 | Bhuiyan M.Z.A. et al.: *ACM TOSN* 10(4):68 (2014); *IEEE TC* 64(2):382–395 (2015, FTSHM, đặt cảm biến dự phòng); *IEEE TDSC* 14(4):363–376 (2017, DependSHM, phát hiện lỗi và dựng lại tín hiệu trực tuyến) | 10.1145/2533669; 10.1109/TC.2013.195; 10.1109/TDSC.2015.2469655 | V | Bố trí đa mục tiêu (truyền thông, chịu lỗi, tuổi thọ) và chịu lỗi bằng dư thừa |
| A29 | Kullaa J. (2022). Structural health monitoring using wireless sensor networks with nonsimultaneous sampling. *EWSHM 2022*, LNCE, 396–405 | 10.1007/978-3-031-07254-3_41 | V metadata, S nội dung | Nút gửi hàm tự tương quan, khỏi cần đồng bộ |

### A6. Mười tài liệu ưu tiên cho nhánh A

1. Lynch & Loh 2006
2. O'Connor et al. 2014
3. Li et al. 2016 (30 s tái đồng bộ)
4. Fu et al. 2018 (khởi tạo 0.92 s)
5. Gkoktsi & Giaralis 2017
6. Klis & Chatzi 2017
7. Alippi et al. 2010
8. Ercan & Papadimitriou 2021
9. Nishat et al. 2025
10. Bhuiyan et al. 2015

### A7. Chưa kiểm được

- Thời lượng đồng bộ trước khi đo của Fu et al. 2021 (con số < 1 s chưa xác nhận).
- Con số 30 s chỉ xác nhận qua nguồn thứ cấp (Li et al. 2016); bản gốc Nagayama & Spencer 2007 bị chặn tải. Trích cả hai.
- Nội dung chỉ xác nhận một phần: O'Connor 2014 (nền tảng, cây cầu, con số 10–60 %); Nishat 2025 (định nghĩa chất lượng dịch vụ); Kullaa 2022; Mascarenas 2013 (tóm theo bản hội nghị 2011); Spencer 2017 và Park 2008 (chỉ metadata).

---

## Tổng hợp: kiểm độ mới qua cả ba nhánh

Cả ba agent đều **không tìm thấy** bài nào (trong SHM hay ngoài SHM) thiết kế lịch duty cycle của nút sống để dựng lại nút đã hỏng, với một chỉ số sai số tiên nghiệm và mô hình năng lượng gồm số mẫu cộng c × số lần đánh thức. Mỗi bài gần nhất chỉ có một phần:

| Bài gần nhất | Có gì | Thiếu gì so với VS4 |
|---|---|---|
| Krause et al. 2011 (ESPASS) | Đặt cảm biến cùng lịch kích hoạt, dự đoán ở vị trí không đo, giới hạn tuổi thọ | Không có cảm biến hỏng, không có phí đánh thức, không có cụm thời gian, không có dữ liệu kết cấu |
| Liu et al. 2014 | Lịch tuần hoàn, giới hạn số kích hoạt mỗi chu kỳ | Năng lượng chỉ đếm số kích hoạt; không có cảm biến hỏng |
| Nishat et al. 2025 | Lập lịch duty cycle trong SHM | Mục tiêu là hao mòn pin, không phải sai số ở kênh mất |
| Gkoktsi et al. 2017/2019 | Mẫu lấy dưới Nyquist đặt trước | Giống nhau trên mọi nút, nhắm phân tích modal |
| Ercan & Papadimitriou 2021 | Chỉ số tiên nghiệm cho virtual sensing | Chỉ theo không gian, không có thời gian và năng lượng |
| Brunelli & Caione 2015 | Tính năng lượng CS có số hạng khởi động | Không phải SHM, không lập lịch để dựng lại kênh mất |
| Kullaa 2010/2013; Ma et al. 2022; Wan & Ni 2019 | Dựng lại cảm biến bằng Gauss/GP từ dữ liệu lành | Không có lấy mẫu một phần, không thiết kế lịch |

**Kết luận cho bài:** tuyên bố được cái mới ở **thiết kế lịch** (đối tượng là sai số ở cảm biến đã hỏng; lịch có cấu trúc cụm, chu kỳ và phí đánh thức; kiểm trên dữ liệu cầu thật). **Không** tuyên bố bộ ước lượng là mới (Kullaa 2010 là tiền lệ), và **không** tuyên bố tiêu chí thiết kế là mới (A-optimal là chuẩn; Chamon & Ribeiro 2017 cho cơ sở lý thuyết của tham lam). Vì không có quyền truy cập Scopus hoặc Web of Science, nên ghi "to our knowledge" khi viết.

## Danh sách cần kiểm bằng thư viện trước khi nộp

*Đã kiểm 03/10/2026, kết quả chi tiết ở `CITATION_CHECK.md`. Tóm tắt: Kullaa 2010 dùng trễ thời gian (xác nhận); 30 s không có trong Nagayama & Spencer 2007 (bản gốc ghi 6 s), trích Li et al. 2016 / Jang et al. 2010; "< 1 s" lấy từ luận án Fu 2019; M-A352 sleep 1.3 mA; CC2420 1.0 ms; Chamon & Ribeiro 2017 tr. 5403–5412; Ertin et al. 2003 LNCS 2634:405–416; Baras & Bensoussan 1989 SIAM J. Control Optim. 27(4):786–813; Carson 2012 tr. 1185–1212; Duarte-Carvajalino TSP 61(3) 2013; Wang, Liu, Das 2010 là bài về lấy mẫu bất đồng bộ trong WSN nói chung (không riêng SHM); Tzoumas 2017 nhiều ứng viên, cần chọn; Yang & Nagarajaiah 2016: tóm tắt không kết luận phương pháp nào tốt hơn. Còn mở: mục 7 (Tzoumas) và mục 8 (Yang & Nagarajaiah, cần toàn văn).*

1. Kullaa 2010: việc dùng trễ thời gian (đọc toàn văn).
2. Fu et al. 2021: thời lượng đồng bộ trước khi đo.
3. Nagayama & Spencer 2007: bản gốc cho con số 30 s.
4. Dòng sleep M-A352 (1.1 hay 1.3 mA).
5. Khởi động thạch anh CC2420 (1.0 ms).
6. Chamon & Ribeiro 2017: số trang; Ertin et al. 2003: số tập LNCS; Baras & Bensoussan 1989: số kỳ.
7. Duarte-Carvajalino et al. 2013 và Carson et al. 2012: lệch thông tin giữa các nguồn.
8. Yang & Nagarajaiah 2016: kết luận phương pháp nào tốt hơn.
9. Nội dung chỉ có qua đoạn trích: O'Connor 2014, Nishat 2025, Ma et al. 2022, Petersen et al. 2022, Wang, Liu, Das 2010, Krause 2008 Robust, Tzoumas 2017.

## Nhánh B–C. Virtual sensing bằng GP/Kalman, khôi phục dữ liệu, statistical CS

Mọi mục đã kiểm metadata trên Crossref (tác giả, tựa, tạp chí, tập, trang, DOI). Trang ScienceDirect, MDPI và ADS chặn tải (HTTP 403 hoặc quá thời gian), nên với một số bài Elsevier, phần **nội dung** chỉ lấy từ đoạn trích tóm tắt; các bài đó ghi "nội dung: S".

### B1. Virtual sensing và dựng lại tín hiệu bằng phương pháp xác suất trong SHM

| # | Trích dẫn | DOI | KT | Đóng góp | Liên hệ với VS4 |
|---|---|---|---|---|---|
| 1 | Kullaa J. (2010). Sensor validation using minimum mean square error estimation. *MSSP* 24(5):1444–1457 | 10.1016/j.ymssp.2009.12.001 | V (nội dung: S) | Ước lượng một cảm biến từ các cảm biến còn lại bằng MMSE Gauss, học trên dữ liệu lành; dùng cả tương quan không gian lẫn trễ thời gian; lập luận cần trễ khi số mode hoạt động vượt số cảm biến | **Tiền lệ gần nhất của bộ ước lượng, phải trích rõ.** Phần mới của VS4: mất trọn cảm biến kết hợp lấy mẫu một phần, nugget chọn bằng CV, so với CS, thiết kế lịch dựa trên vết. **Phải đọc toàn văn để xác nhận việc dùng trễ thời gian** |
| 2 | Kullaa J. (2013). Detection, identification, and quantification of sensor fault in a sensor network. *MSSP* 40(1):208–221 | 10.1016/j.ymssp.2013.05.007 | V | Mô hình mạng như GP, MMSE cho từng cảm biến, kiểm định GLR phân loại 7 kiểu lỗi (gồm hỏng hẳn) trên cầu gỗ | Bài đó chẩn đoán lỗi; VS4 coi nút hỏng đã biết và lo dựng lại khi lấy mẫu tiết kiệm năng lượng |
| 3 | Kullaa J. (2019). Bayesian virtual sensing in structural dynamics. *MSSP* 115:497–513 | 10.1016/j.ymssp.2018.06.010 | V (nội dung: S) | Khử nhiễu bằng virtual sensing thực nghiệm Bayes, rồi mở rộng ra toàn trường bằng modal expansion | VS4 thuần dữ liệu, không cần mô hình FE, nhắm kênh mất |
| 4 | Wan H.-P., Ni Y.-Q. (2019). Bayesian multi-task learning methodology for reconstruction of structural health monitoring data. *Structural Health Monitoring* 18(4):1282–1309 | 10.1177/1475921718794953 | V | GP nhiều đầu ra, tương quan giữa các nhiệm vụ học từ dữ liệu; khôi phục khối dữ liệu mất lớn trên Canton Tower; lựa chọn hàm hiệp phương sai ảnh hưởng mạnh tới độ chính xác | Cùng họ ước lượng. VS4 dùng hiệp phương sai trễ thực nghiệm thay cho kernel tham số, làm trên gia tốc tần số cao, và thiết kế việc lấy mẫu |
| 5 | Ma Y., He Y., Wang L., Zhang J. (2022). Probabilistic reconstruction for spatiotemporal sensor data integrated with Gaussian process regression. *Probab. Eng. Mech.* 69:103264 | 10.1016/j.probengmech.2022.103264 | V (nội dung: S) | GPR kết hợp thông tin không gian và thời gian của các cảm biến đồng bộ, có phát hiện lỗi và ước lượng bất định hậu nghiệm; gia tốc Canton Tower, tốt hơn ANN | **Đối thủ trực tiếp nhất.** VS4 thêm lấy mẫu một phần, so sánh với CS, và dùng hiệp phương sai hậu nghiệm để thiết kế trước |
| 6 | Petersen Ø.W., Øiseth O., Lourens E. (2022). Wind load estimation and virtual sensing in long-span suspension bridges using physics-informed Gaussian process latent force models. *MSSP* 170:108742 | 10.1016/j.ymssp.2021.108742 | V (tóm tắt: S) | GP latent force model cộng Kalman modal để ước lượng tải gió và phản ứng trên cầu Hardanger; siêu tham số bằng hợp lý cực đại | Cùng cầu, nhưng VS4 không cần mô hình. Trích như phương án dựa trên mô hình |
| 7 | Nayek R., Chakraborty S., Narasimhan S. (2019). A Gaussian process latent force model for joint input-state estimation in linear structural systems. *MSSP* 128:497–530. Rogers T.J., Worden K., Cross E.J. (2020). On the application of Gaussian process latent force models for joint input-state-parameter estimation. *MSSP* 140:106580 | 10.1016/j.ymssp.2019.03.048; 10.1016/j.ymssp.2019.106580 | V | Đặt prior GP lên lực chưa biết trong mô hình trạng thái mở rộng, suy luận bằng Kalman; Rogers thêm ước lượng tham số | Cần mô hình kết cấu; VS4 chỉ cần bản ghi lành |
| 8 | Lourens E. et al. (2012). An augmented Kalman filter for force identification in structural dynamics. *MSSP* 27:446–460. Eftekhar Azam S., Chatzi E., Papadimitriou C. (2015). A dual Kalman filter approach for state estimation via output-only acceleration measurements. *MSSP* 60–61:866–886. Papadimitriou C., Fritzen C.-P., Kraemer P., Ntotsios E. (2011). Fatigue predictions in entire body of metallic structures from a limited number of vibration sensors using Kalman filtering. *SCHM* 18(5):554–573 | 10.1016/j.ymssp.2011.09.025; 10.1016/j.ymssp.2015.02.001; 10.1002/stc.395 | V | Kalman mở rộng (lực là trạng thái), Kalman kép (sửa trôi khi chỉ đo gia tốc), virtual sensing toàn trường bằng Kalman | Dựa trên mô hình vật lý; VS4 dựa trên dữ liệu |
| 9 | Ercan T., Papadimitriou C. (2021). Optimal sensor placement for reliable virtual sensing using modal expansion and information theory. *Sensors* 21(10):3400 | 10.3390/s21103400 | V (tóm tắt: S) | Đặt cảm biến để tối đa thông tin kỳ vọng về các đại lượng ở vị trí virtual sensing | Chỉ số vết hậu nghiệm của VS4 là bản theo thời gian: thiết kế A-optimal cho lịch lấy mẫu thay vì vị trí |

### B2. Khôi phục dữ liệu mất trong SHM (các phương án thay thế)

| # | Trích dẫn | DOI | KT | Đóng góp | Liên hệ với VS4 |
|---|---|---|---|---|---|
| 10 | Bao Y., Li H., Sun X., Yu Y., Ou J. (2013). Compressive sampling-based data loss recovery for wireless sensor networks used in civil structural health monitoring. *SHM* 12(1):78–95. Bao Y., Tang Z., Li H. (2020). Compressive-sensing data reconstruction for structural health monitoring: a machine-learning approach. *SHM* 19(1):293–304 | 10.1177/1475921712462936; 10.1177/1475921719844039 | V (bài 2020 có trên arXiv:1901.01995) | Bài 2013 là bài gốc dùng CS khôi phục gói tin mất; bài 2020 biến dựng lại CS thành huấn luyện mạng có giám sát, dùng mục tiêu CS làm hàm mất mát | Đây là các baseline thưa mà VS4 so sánh |
| 11 | Huang Y., Beck J.L., Wu S., Li H. (2014). Robust Bayesian compressive sensing for signals in structural health monitoring. *CACAIE* 29(3):160–179. Huang Y., Beck J.L., Wu S., Li H. (2016). Bayesian compressive sensing for approximately sparse signals and application to SHM signals for data loss recovery. *Probab. Eng. Mech.* 46:62–79 | 10.1111/mice.12051; 10.1016/j.probengmech.2016.08.001 | V (arXiv 1412.4383, 1503.08272) | Sparse Bayesian learning có định lượng bất định, xử lý bền tham số phụ; khôi phục dữ liệu cầu bị mất | Prior của họ là thưa trên từng tín hiệu; prior của VS4 là Gauss học tương quan giữa các cảm biến |
| 12 | Yang Y., Nagarajaiah S. (2016). Harnessing data structure for recovery of randomly missing structural vibration responses time history: Sparse representation versus low-rank structure. *MSSP* 74:165–182 | 10.1016/j.ymssp.2015.11.009 | V | So sánh khôi phục thưa (CS) với hoàn thiện ma trận hạng thấp nhiều kênh cho mẫu mất ngẫu nhiên | VS4 so sánh tương tự (thưa với tương quan Gauss) nhưng cho kiểu mất có cấu trúc: mất trọn kênh cộng duty cycling. **Chưa xác nhận bài kết luận phương pháp nào tốt hơn** |
| 13 | Chen S.-Y., Wang Y.-W., Ni Y.-Q. (2025). Multi-channel lost data recovery for structural health monitoring by structured low-rank matrix completion. *SHM*, OnlineFirst 11/03/2025 | 10.1177/14759217251319514 | V (chưa có tập, trang) | Hoàn thiện ma trận hạng thấp có cấu trúc (có vẻ là Hankel) cho dữ liệu mất nhiều kênh | Đối thủ hạng thấp mới nhất |
| 14 | Ren P., Chen X., Sun L., Sun H. (2021). Incremental Bayesian matrix/tensor learning for structural monitoring data imputation and response forecasting. *MSSP* 158:107734 | 10.1016/j.ymssp.2021.107734 | V (arXiv:2007.00790) | Phân rã Bayes theo thời gian với động lực VAR, thử với mất ngẫu nhiên và có cấu trúc trên dữ liệu biến dạng và nhiệt độ cầu bê tông | Dữ liệu tựa tĩnh, chậm; VS4 làm với gia tốc rộng băng |
| 15 | Niu J., Li S., Li Z. (2022). Restoration of missing structural health monitoring data using spatiotemporal graph attention networks. *SHM* 21(5):2408–2419. Lei X., Sun L., Xia Y. (2021). Lost data reconstruction for structural health monitoring using deep convolutional generative adversarial networks. *SHM* 20(4):2069–2087 | 10.1177/14759217211056832; 10.1177/1475921720959226 | V | Điền dữ liệu bằng học sâu, dùng tương quan không gian × thời gian | VS4 đưa ra phương án dạng đóng, diễn giải được, và cho ước lượng bất định trước khi triển khai |

### C1. Statistical CS, thiết kế phép đo và GP không gian × thời gian

| # | Trích dẫn | DOI | KT | Đóng góp | Liên hệ với VS4 |
|---|---|---|---|---|---|
| 16 | Yu G., Sapiro G. (2011). Statistical compressed sensing of Gaussian mixture models. *IEEE TSP* 59(12):5842–5858 | 10.1109/TSP.2011.2168521 | V (arXiv:1101.5785) | Với tín hiệu Gauss, O(k) phép đo ngẫu nhiên và bộ giải tuyến tính (Wiener) đạt sai số gần tốt nhất của xấp xỉ k số hạng; với hỗn hợp Gauss, bộ giải tuyến tính từng khúc tốt hơn CS thưa | Khung lý thuyết của VS4 |
| 17 | Duarte-Carvajalino J.M., Yu G., Carin L., Sapiro G. (2013). Task-driven adaptive statistical compressive sensing of Gaussian mixture models. *IEEE TSP* 61(3):585–600 | 10.1109/TSP.2012.2225054 | V (arXiv:1201.5404; **arXiv ghi TSP 60(7), 2012, Crossref ghi 61(3), 2013; đang dùng theo Crossref**) | Thiết kế ma trận đo bằng tiêu chí thông tin, thích nghi theo lớp tín hiệu | Tiền lệ thiết kế phép đo từ prior. VS4 giới hạn ở toán tử chọn (cảm biến nào ghi lúc nào) và dùng tiêu chí vết |
| 18 | Carson W.R., Chen M., Rodrigues M.R.D., Calderbank R., Carin L. (2012). Communications-inspired projection design with application to compressive sensing. *SIAM J. Imaging Sci.* 5(4):1185–1212 | 10.1137/120878380 | V (**trang: Crossref 1185–1212, một trang Duke ghi 1182–1212**) | Chọn phép chiếu tối đa thông tin tương hỗ I(x; y) giữa tín hiệu và phép đo với prior đã biết (ví dụ GMM) | Phiên bản theo lý thuyết thông tin của bài toán thiết kế lịch |
| 19 | Renna F., Calderbank R., Carin L., Rodrigues M.R.D. (2014). Reconstruction of signals drawn from a Gaussian mixture via noisy compressive measurements. *IEEE TSP* 62(9):2265–2277 | 10.1109/TSP.2014.2309560 | V | Xác định, sai số tới một phép đo, số phép đo cần để sàn sai số MMSE biến mất, phụ thuộc hạng của các ma trận hiệp phương sai | Giải thích vì sao kích thích băng hẹp (hạng thấp) cho CS hoà, còn rộng băng thì prior tương quan thắng |
| 20 | Duarte M.F., Baraniuk R.G. (2012). Kronecker compressive sensing. *IEEE TIP* 21(2):494–504 | 10.1109/TIP.2011.2165289 | V | Cơ sở thưa và phép đo dạng Kronecker (tách được) cho tín hiệu nhiều chiều, ví dụ không gian × thời gian | Bản thưa tương ứng của prior không gian × thời gian trong VS4 |
| 21 | Cressie N., Wikle C.K. (2011). *Statistics for Spatio-Temporal Data*. Wiley. ISBN 978-0-471-69274-4 | | S (chỉ qua trang bán sách) | Tài liệu chuẩn về kriging không gian × thời gian và hàm hiệp phương sai | Cơ sở cho nhận định "Gauss liên hợp = kriging không gian × thời gian" |
| 22 | (tuỳ chọn) Papatheou E., Tatsis K., Agathos K., Haywood-Alexander M., Dervilis N., Worden K. (2023). On the use of model-based versus data-based approaches for virtual sensing in SHM. *IWSHM 2023*, DEStech | 10.12783/shm2023/37061 | V | So sánh modal expansion với hồi quy GP cho virtual sensing | (tham khảo) |

### C2. Mười tài liệu ưu tiên cho nhánh B–C

1. Kullaa 2010
2. Wan & Ni 2019
3. Ma et al. 2022
4. Yu & Sapiro 2011
5. Yang & Nagarajaiah 2016
6. Petersen et al. 2022
7. Huang et al. 2016 (cùng 2014)
8. Duarte-Carvajalino et al. 2013
9. Renna et al. 2014
10. Chen, Wang & Ni 2025

Dự phòng cho lập luận thiết kế: Krause 2008; Ercan & Papadimitriou 2021.

### C3. Đoạn định vị (bản nháp tiếng Anh, khoảng 150 từ)

> Reconstructing lost channels by Gaussian conditioning is not new. Kullaa estimated faulty accelerometers by minimum-mean-square-error estimation from spatial and temporal correlations learned on healthy data [Kullaa 2010], and multi-output Gaussian-process regression has recovered missing monitoring records [Wan & Ni 2019; Ma et al. 2022]. Model-based virtual sensing with augmented or dual Kalman filters and Gaussian-process latent force models [Lourens et al. 2012; Eftekhar Azam et al. 2015; Petersen et al. 2022] requires a structural model. Data-loss recovery has relied on sparsity [Bao et al. 2013; Huang et al. 2016], low rank [Yang & Nagarajaiah 2016; Chen et al. 2025] or deep networks [Niu et al. 2022], usually for randomly dropped samples rather than permanently failed nodes. No new estimator is therefore claimed here. Whole-sensor failure and duty-cycled recording are treated as a single statistical compressive-sensing problem [Yu & Sapiro 2011; Renna et al. 2014], and the posterior-covariance trace, computable before deployment, is used to design the sampling schedule, a temporal analogue of information-based sensor placement [Ercan & Papadimitriou 2021; Krause et al. 2008].

### C4. Chưa kiểm được

- Tóm tắt chỉ đọc qua đoạn trích (trang nhà xuất bản bị chặn): Kullaa 2010, Kullaa 2019, Ma et al. 2022, Petersen et al. 2022. **Riêng Kullaa 2010: kiểm toàn văn việc dùng trễ thời gian.**
- Yang & Nagarajaiah 2016: chưa xác nhận kết luận phương pháp nào tốt hơn.
- Chen, Wang & Ni 2025: chưa có tập, trang; cấu trúc Hankel và kiểu mất lấy từ đoạn trích của một bài PolyU liên quan.
- Duarte-Carvajalino et al. 2013 và Carson et al. 2012: lệch thông tin giữa các nguồn (xem bảng).
- Không tìm thấy bài tổng quan riêng về virtual sensing của Vettori et al. Có Vettori, Di Lorenzo, Peeters, Chatzi (2024), *MSSP* 213:111303, về hàm hiệp phương sai cho GP latent force model (Crossref). Về Tatsis et al. chỉ thấy một hướng dẫn 2022 về suy luận Bayes tuần tự (arXiv:2201.08180), chưa kiểm nơi đăng.
- Tác giả đầu của Petersen et al. 2022 là Ø.W. Petersen (Øyvind Wiig Petersen); một đoạn trích ghi "Petersen, W." là sai.
- Năm xuất bản trực tuyến khác năm in: Kullaa 2019 (trực tuyến 2018), Papadimitriou 2011 (2010), Niu 2022 (2021), Lei 2021 (2020). Bảng dùng năm in.
