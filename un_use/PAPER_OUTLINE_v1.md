# VS4 — Dàn ý bài báo (mỗi mục một đoạn tóm tắt)

**Tựa:** *Energy-aware space–time sampling schedules for virtual sensing with failed and battery-limited wireless sensors*
· **tựa chạy:** *Space–time sampling schedules for virtual sensing*
**Tạp chí nhắm:** Structural Health Monitoring (SAGE) hoặc Structural Control and Health Monitoring · **Hình dự kiến:** 7 · **Bảng:** 4

> Mục lục và mức sẵn sàng: `PAPER_TOC.md`. Số liệu và file nguồn: `FEASIBILITY_TEST.md`. Văn liệu: `LITERATURE_related_work.md`.
> Số liệu c ≥ 8 và phần chu kỳ lịch đã cập nhật sau khi sửa cách tính năng lượng (nút ghi liên tục cả chu kỳ tính 0 lần đánh thức) và chạy lại ngày 03/10 (`FEASIBILITY_TEST.md` mục 19).

---

## Abstract

Bản tóm tắt nêu bài toán, cách làm, dữ liệu và kết quả trong khoảng 250 từ. Trên cầu, cảm biến không dây vừa có thể chết vừa phải tiết kiệm pin, nên tín hiệu ở các vị trí chết phải dựng lại từ những nút sống chỉ ghi một phần thời gian. Bài học hiệp phương sai có trễ từ dữ liệu lúc cầu còn lành, dựng lại các nút chết bằng ước lượng bình phương trung bình tối thiểu (MMSE) Gauss không gian × thời gian, và dùng sai số kỳ vọng tính trước của ước lượng đó để thiết kế lịch: nút sống nào ghi, lúc nào, ghi bao lâu, theo ngân sách năng lượng gồm số mẫu cộng c × số lần đánh thức. Trên cầu treo Hardanger (gió, 2 Hz) và cầu giàn HBTA (máy kích, 100 Hz, kể cả bản ghi hư hại), lịch thiết kế giảm sai số 1.35–1.54 lần so với lịch so le khi đánh thức không tốn năng lượng, 1.6–2.9 lần khi mỗi lần đánh thức tốn 2–8 mẫu, và 2.4–17 lần khi tốn 32 mẫu. Chu kỳ lịch bằng cửa sổ ước lượng là đủ. Lịch thiết kế thắng cả quy tắc "gom năng lượng vào ít nút" dù quy tắc đó được chọn tham số tốt nhất trên dữ liệu test; chỉ số tính trước xếp đúng 277/280 cặp lịch; lịch vẫn bền khi có thêm nút chết. Bài kết bằng các quy tắc vận hành và cách quy đổi c từ datasheet.

---

## 1. Introduction

Phần mở đầu nêu hai ràng buộc thường được xét riêng nhưng xảy ra cùng lúc: cảm biến chết, thường nhiều cái một lúc (Storm Nina làm 8/20 gia tốc kế trên cầu Hardanger dừng cùng lúc), và nút sống phải tiết kiệm pin nên chỉ ghi theo cụm. Hiện nay duty cycle được chọn giống nhau cho mọi nút, thường cho tất cả cùng thức, và năng lượng chỉ tính theo số mẫu, trong khi mỗi lần đánh thức tốn đáng kể (khởi tạo nút khoảng 0.9 s; đồng bộ đồng hồ tới 30 s trên nền tảng cũ). Cách chọn lịch ảnh hưởng mạnh tới sai số dựng lại: trên HBTA, cho mọi nút thức cùng lúc thì sai số 0.6–0.9, còn với cùng năng lượng mà lệch pha các nút thì sai số giảm 6–47 lần. Bộ dựng lại Gauss (Kullaa 2010) và thiết kế thí nghiệm bằng thuật toán tham lam đã có, nhưng chưa ai dùng chúng để thiết kế lịch cho nút sống nhằm dựng lại nút chết, có tính chi phí đánh thức. Mục này kết bằng bốn đóng góp (công thức hoá bài toán; thiết kế lịch tiên nghiệm; bằng chứng cho prior tương quan; quy tắc vận hành) và bố cục bài.

---

## 2. Related work

Mục này định vị bài so với bốn nhánh văn liệu, viết thành đoạn văn liền. Thứ nhất, năng lượng trong SHM không dây: lấy mẫu thích nghi, đánh thức theo sự kiện, chi phí khởi tạo và đồng bộ, và lập lịch nhằm cân bằng hao mòn pin (Nishat et al. 2025), nhưng chưa nhắm sai số ở nút chết. Thứ hai, compressive sampling trên nút và khôi phục dữ liệu mất (thưa, hạng thấp, học sâu): các phương pháp này khôi phục mẫu bị bỏ hoặc bị mất của nút còn chạy, không phải nút đã hỏng hẳn, và tính năng lượng theo mẫu, không tính phí đánh thức. Thứ ba, virtual sensing: dựa trên mô hình (Kalman, GP latent force) hoặc dựa trên dữ liệu (MMSE của Kullaa, GP nhiều đầu ra); bộ dựng lại của bài thuộc nhánh này và bài không tuyên bố bộ ước lượng là mới. Thứ tư, lý thuyết chọn và lập lịch cảm biến: thiết kế A-optimal, tính gần supermodular của vết hiệp phương sai (Chamon & Ribeiro 2017), lập lịch tuần hoàn (Liu et al. 2014) và lập lịch cùng bố trí (Krause et al. 2011); các bài này đếm năng lượng theo số kích hoạt và giả định mạng còn nguyên. Đoạn cuối nêu khoảng trống: theo hiểu biết của tác giả, chưa có nghiên cứu thiết kế lịch lấy mẫu của nút sống để dựng lại nút đã hỏng với mô hình năng lượng có phí đánh thức.

---

## 3. Method

Mục này trình bày toàn bộ phương pháp theo trình tự bài toán → công cụ → thiết kế, không phụ thuộc vào một kết cấu cụ thể. Mục 3.1 định nghĩa bài toán và mô hình năng lượng; mục 3.2 trình bày bộ dựng lại MMSE và chỉ số sai số tính trước r_cs; mục 3.3 trình bày các thuật toán thiết kế lịch dùng r_cs làm mục tiêu. Phương pháp chỉ cần bản ghi lành của kết cấu và giá trị chi phí đánh thức c của phần cứng.

### 3.1. Problem and energy model

Mạng có n nút; tập O đã chết, tập A còn sống. Thời gian chia thành các chu kỳ dài P mẫu; lịch là một mặt nạ nhị phân trên A × P cho biết nút nào ghi ở mẫu nào, lặp lại mỗi chu kỳ, và trong thiết kế chính mỗi nút chỉ ghi một cụm liên tục mỗi chu kỳ, tức đánh thức tối đa một lần. Năng lượng mỗi chu kỳ là số mẫu ghi cộng c × số lần đánh thức, trong đó một nút ghi liên tục không tính lần đánh thức nào. Chi phí c quy về số mẫu tương đương bằng công thức c ≈ thời gian đánh thức × tần số lấy mẫu (khi công suất lúc khởi động xấp xỉ lúc ghi), nên người đọc đặt được c từ datasheet. Ngân sách so sánh được lấy bằng năng lượng của lịch so le chuẩn với tỉ lệ ghi q, để mọi lịch được so ở cùng năng lượng.

### 3.2. Minimum mean-square-error estimation and a priori error index

Hiệp phương sai có trễ C(τ) giữa các nút được học một lần từ bản ghi lành và ghép thành hiệp phương sai liên hợp không gian × thời gian trên cửa sổ 64 mẫu. Tín hiệu ở nút chết được dựng lại bằng kỳ vọng có điều kiện Gauss từ những mẫu mà nút sống đã ghi trong cửa sổ, tức ước lượng MMSE, tương đương kriging không gian × thời gian. Một số hạng nhiễu (nugget) được cộng vào để đại diện cho nhiễu đo và sai lệch mô hình, và được chọn bằng cross-validation theo nhóm điều kiện chỉ trên dữ liệu lành: Hardanger dùng nugget tỉ lệ theo SNR của cửa sổ, HBTA dùng nugget cố định. Chỉ số r_cs là vết hiệp phương sai hậu nghiệm của các mẫu ở nút chết chia cho vết tiên nghiệm, tức NMSE kỳ vọng, tính được trước khi có dữ liệu; với lịch tuần hoàn khớp cửa sổ, mỗi pha cửa sổ chỉ cần một ma trận gain. Mục này ghi rõ bộ ước lượng không mới (Kullaa 2010) và đặt nó trong khung statistical compressive sensing.

### 3.3. Schedule design

Bài toán thiết kế là chọn lịch có r_cs nhỏ nhất trong ngân sách năng lượng. Thuật toán cơ sở chọn tham lam từng mẫu (nút, thời điểm) làm giảm vết hậu nghiệm nhiều nhất, cập nhật hạng 1 sau mỗi bước. Biến thể chính giữ ràng buộc một cụm mỗi nút: mỗi bước hoặc mở cụm mới cho một nút chưa bật (một mẫu, hoặc cả khối 2, 4, 8 mẫu để không bị cận thị khi c lớn), hoặc kéo dài cụm sẵn có ở hai đầu; nước đi được chọn theo tỉ số lợi trên chi phí năng lượng, với lazy evaluation; cuối cùng pha các cụm được tinh chỉnh bằng coordinate descent. Chu kỳ P là một biến thiết kế, được chọn bằng cách so r_cs giữa các chu kỳ. Khi có thêm nút chết, lịch được giữ nguyên hoặc thiết kế lại tuỳ nút đó có thuộc tập nút được ưu tiên hay không. Mục này nói rõ: vết hiệp phương sai chỉ gần supermodular, còn ràng buộc cụm và phí đánh thức nằm ngoài các bảo đảm lý thuyết đã biết, nên thuật toán là heuristic có cơ sở; thời gian chạy từ vài giây (Hardanger) tới vài phút (HBTA).

---

## 4. Data and protocol

Mục này mô tả dữ liệu, kịch bản thử và các phương pháp so sánh, đủ để người đọc lặp lại thí nghiệm. Mọi thí nghiệm học từ bản ghi lành và đánh giá mù trên bản ghi khác (bão chưa dùng để học ở Hardanger; trạng thái hư hại ở HBTA). Lấy mẫu một phần được mô phỏng bằng cách che bớt mẫu trên bản ghi đủ mẫu.

### 4.1. Structures and data

Cầu treo Hardanger có 20 gia tốc kế; dữ liệu dùng ở 2 Hz cho hai phương ngang và đứng; hiệp phương sai học từ 307 bản ghi lành (gió nhẹ, bão Tor và Roar, đợt đo thường), còn bão Ole và Urd làm dữ liệu test mù. Cầu giàn HBTA (Hell Bridge Test Arena) có 58 kênh phương đứng ở 100 Hz, lọc băng 0.5–40 Hz; hiệp phương sai học từ 10 bản ghi lành gồm cả quét sine (SM) và nhiễu (NM) ở hai vị trí máy kích. Dữ liệu test của HBTA gồm các bản ghi hư hại: năm bản ghi quét ở vị trí P1 (mỗi bản ghi ba đoạn), và tám cặp bản ghi P2_DS1–8 với hai kiểu kích thích NM và SM. Bảng 1 tóm tắt hai kết cấu và cách chia dữ liệu.

### 4.2. Test scenarios

Các mẫu mất cảm biến gồm mẫu thật Storm Nina (8/20), mất cả một bên và mất ngẫu nhiên 8 nút ở Hardanger; mất ngẫu nhiên 18 nút, mất cụm 18 nút, mất cả một tường bên và mất một hàng dầm ở HBTA. Ngân sách lấy mẫu là tỉ lệ ghi q ∈ {0.5, 0.25, 0.1}. Chi phí đánh thức c ∈ {0, 2, 8, 32} được đối chiếu với phần cứng (Bảng 2): nút ngủ sâu ở 2 Hz cho c ≈ 2–4; nút ngủ nhẹ ở 100 Hz cho c ≈ 1–2; nút ngủ sâu ở 100 Hz cho c ≈ 90–200, nằm ngoài dải thử và được nêu là giới hạn. Chu kỳ lịch P lấy từ 64 tới 512 mẫu.

### 4.3. Baselines and error metric

Để so prior ở mục 5.1, bộ dựng lại được so với các baseline công bằng:
- CS thưa theo DCT từng nút (OMP) và thưa chung giữa các nút (SOMP), mỗi cách đi kèm bộ lọc FIR không gian;
- nội suy cộng FIR được huấn luyện lại trên dữ liệu đã nội suy;
- Gauss tuần tự (thời gian rồi không gian);
- Gauss chỉ dùng thông tin không gian.

Để so lịch ở mục 5.3, lịch thiết kế được so với:
- lịch đồng bộ;
- lịch so le với pha ngẫu nhiên;
- lịch độ dài đều nhưng pha tối ưu;
- quy tắc "gom ngây thơ" (chọn ngẫu nhiên k nút, k tốt nhất chọn trên test);
- lịch khe tự do (tham chiếu không ràng buộc).

Thước đo là NMSE ở các nút chết, lấy trung vị trên các bản ghi test, kèm r_cs và số lần đánh thức mỗi chu kỳ.

---

## 5. Results

Mục kết quả đi theo trình tự logic của lập luận: trước hết chứng minh bộ dựng lại được chọn đúng (5.1), rồi chứng minh chỉ số tính trước của nó tin được để thiết kế (5.2), rồi cho thấy lịch thiết kế bằng chỉ số đó tốt hơn các cách lập lịch thông thường trong mọi điều kiện năng lượng (5.3), và cuối cùng cho thấy lịch vẫn dùng được khi điều kiện thay đổi sau khi triển khai (5.4). Mục 5.3 là bằng chứng cho đóng góp chính; 5.1 và 5.2 là nền móng; 5.4 là tính thực tế.

### 5.1. Reconstruction prior

Trên Hardanger, bộ dựng lại MMSE không gian × thời gian thắng mọi baseline công bằng ở 90/90 ô, khoảng 3–5 lần; con số 16.5 lần trong các thử nghiệm ban đầu là do baseline bị đặt sai (FIR huấn luyện trên dữ liệu sạch), và bài báo con số công bằng. Thông tin không gian đơn thuần là vô dụng, và tách thành hai bước (thời gian rồi không gian) mất phần lớn lợi ích, nên ghép liên hợp không gian × thời gian là điều kiện cần. Trên HBTA, cùng cây cầu, cùng trạng thái hư hại và chỉ đổi kiểu kích thích: với nhiễu rộng băng, CS thưa theo tần số hỏng hẳn (NMSE 0.35–2.4) trong khi bộ dựng lại Gauss tốt hơn 19–109 lần và chỉ kém mốc ghi đủ mẫu 1.05–3 lần; với quét sine băng hẹp, CS dùng được nhưng bộ dựng lại Gauss vẫn ngang hoặc tốt hơn (0.9–1.9 lần). Trên các bản ghi quét ở vị trí P1, khi nugget chọn trung thực trên dữ liệu lành, hai cách gần như chia đôi theo kiểu mất cảm biến: mất theo cụm thì Gauss tốt hơn, mất rải rác thì CS nhỉnh hơn ≤ 15 %. Hình 3 tổng hợp các so sánh này.

### 5.2. Accuracy of the a priori error index

Chỉ số r_cs xếp đúng thứ tự các lịch ở 277/280 cặp so sánh, và trên Hardanger tương quan hạng với sai số thật là khoảng 0.99. Về giá trị tuyệt đối, r_cs khớp trên Hardanger (sai số thật / r_cs ≈ 0.85, hơi bi quan) nhưng đánh giá thấp sai số 4.7–7 lần trên HBTA, vì kích thích quét sine không dừng và kết cấu hư hại khác với trung bình lành mà mô hình đã học. Đoạn kết nêu một nhận xét có tính tổng quát: bài toán thiết kế chỉ cần thứ hạng, nên một chỉ số sai về giá trị nhưng đúng về thứ hạng vẫn đủ để chọn lịch; còn muốn dự báo sai số tuyệt đối thì phải thận trọng khi kích thích không dừng. Hình 4 vẽ r_cs so với sai số thật.

### 5.3. Schedule design under an energy budget

Cho mọi nút thức cùng lúc là thảm hoạ ở 100 Hz (NMSE 0.6–0.9), còn chỉ cần lệch pha đã giảm sai số 6–47 lần. Khi đánh thức không tốn năng lượng, lịch thiết kế với ràng buộc một cụm mỗi nút tốt hơn lịch so le 1.35–1.54 lần (trung vị, tối đa 2.4 lần) mà số lần đánh thức bằng hoặc ít hơn, và bằng hoặc tốt hơn lịch pha tối ưu với độ dài đều ở 25/28 ô. Khi tính chi phí đánh thức, lịch thiết kế có tính c tốt hơn lịch so le 1.6–1.8 lần ở c = 2, 2.1–2.9 lần ở c = 8 và 2.4–17 lần ở c = 32, thắng ở mọi ô; nó vẫn tốt hơn quy tắc "gom ngây thơ" 1.1–2.2 lần dù quy tắc này được chọn k tốt nhất trên test, nghĩa là lợi ích không chỉ đến từ việc gom năng lượng mà từ việc r_cs chọn đúng nút, pha và độ dài. Chu kỳ dài hơn cửa sổ không giúp gì cho lịch thiết kế (P = 64 tốt nhất hoặc chỉ kém dưới 3 %), vì khi c lớn lịch thiết kế đã cho các nút được chọn ghi liên tục, không tốn lần đánh thức nào; chu kỳ dài chỉ giúp lịch so le ngây thơ. Mục kết bằng cơ chế "ít nút, cụm dài": mỗi lần đánh thức tốn c, còn mẫu sau trong cùng cụm mang ít thông tin mới; công thức theo định lý giá trị biên dự đoán đúng thứ hạng độ dài cụm (Spearman 0.89) nhưng ngắn hơn thực tế khoảng 2.8 lần, vì khi nhiều nút cùng bật thì nút mới đem lại ít thông tin hơn. Ở c = 32 số nút thức tăng trở lại vì phần lớn ghi liên tục: lịch biến thành bài toán chọn nút nào luôn bật. Hình 5–7 và Bảng 3 trình bày các kết quả này.

### 5.4. Robustness to additional sensor failures

Lịch được thiết kế cho một tập nút chết; mục này hỏi điều gì xảy ra nếu sau đó có thêm một nút sống chết. Lịch cũ, chỉ bỏ nút vừa chết mà không phân bổ lại, vẫn tốt hơn lịch so le ở 109/112 ô; khi nút chết là nút ngẫu nhiên thì thiết kế lại gần như không thêm gì. Khi nút chết đúng là nút được lịch dồn nhiều mẫu nhất, thiết kế lại lấy lại được 1.28–1.47 lần trên Hardanger và 5–28 % trên HBTA, nơi ngân sách vốn rải trên nhiều nút hơn. Quy tắc vận hành rút ra: chỉ thiết kế lại khi nút chết thuộc tập nút mà lịch ưu tiên, và việc thiết kế lại chỉ mất vài giây đến vài phút. Bảng 4 trình bày số liệu.

---

## 6. Conclusions

Phần kết viết thành đoạn văn, không chia mục con, gồm ba ý. Một là kết quả chính: bộ dựng lại MMSE không gian × thời gian học từ dữ liệu lành là nền móng đúng (thắng 1–2 bậc độ lớn khi kích thích rộng băng), chỉ số tính trước của nó đúng thứ hạng, và lịch thiết kế bằng chỉ số đó tốt hơn các lịch thông thường ở mọi mức chi phí đánh thức. Hai là quy tắc vận hành: lệch pha các nút; khi đánh thức tốn kém thì để chỉ số chọn một số ít nút ghi cụm dài hoặc ghi liên tục; chu kỳ bằng cửa sổ ước lượng là đủ; tính c từ datasheet bằng công thức c ≈ thời gian đánh thức × tần số lấy mẫu; chỉ thiết kế lại khi nút được ưu tiên chết. Ba là giới hạn và hướng tiếp theo: nút ngủ sâu ở 100 Hz (c ≈ 90–200) cần lập lịch theo phiên dài cỡ phút và bộ ước lượng cửa sổ dài; độ lệch do hư hại không hiệu chỉnh được từ dữ liệu lành; lấy mẫu một phần mới được mô phỏng; mới thử trên hai kết cấu.

---

## Appendix A. Combining compressive sensing with the Gaussian reconstructor

Phụ lục này thử một bộ lai: CS-DCT điền chỗ thiếu ở nút sống, sai số của CS được tự ước lượng không cần nhãn bằng cách giấu bớt mẫu quan sát, rồi bộ dựng lại Gauss hoặc FIR được thiết kế có tính sai số đó. Trên bản ghi hư hại của HBTA, bộ lai tốt hơn bộ dựng lại Gauss thuần ở 64/64 cặp, và biến thể CS điền cộng FIR có mô hình nhiễu tốt hơn CS-DCT cũ tới 4.3 lần. Nhưng ablation cho thấy phần lớn lợi ích là tác dụng điều chuẩn trước độ lệch do hư hại: FIR ghi đủ mẫu, khi tăng ridge, cũng tốt lên tương tự. Trên bản ghi lành, cùng thiết kế đó lại kém khoảng 2 lần khi mất rải rác. Kết luận: bộ lai không phải lời giải chung, và vấn đề gốc là độ lệch phân bố chứ không phải chọn prior.

## Appendix B. Wake-up times of sensor-node components

Phụ lục này liệt kê thời gian đánh thức của từng khâu, kèm nguồn:
- gia tốc kế MEMS ADXL355: dưới 10 ms;
- gia tốc kế Epson M-A352: 900 ms từ tắt nguồn, 16 ms từ chế độ ngủ;
- khởi tạo nút Xnode: 0.92 s;
- đồng bộ đồng hồ trước khi đo trên Imote2: khoảng 30 s;
- khởi động thạch anh radio: khoảng 1 ms.

Từ đó quy ra c cho từng kịch bản ngủ nhẹ và ngủ sâu, ở 2 Hz và 100 Hz. Phụ lục cũng nhấn mạnh rằng chỉ bật/tắt cảm biến thì gần như không tiết kiệm năng lượng (0.2 mA so với 170–180 mA của cả nút), nên duty cycling phải áp dụng cho cả nút.

## Appendix C. Fast greedy implementation

Phụ lục này mô tả cách cài đặt thuật toán tham lam đủ nhanh cho mạng lớn (58 nút × 64 mẫu = 3 712 biến). Tử số và đường chéo của lợi ích từng khe được giữ sẵn và chỉ tính lại cho cửa sổ vừa cập nhật; phép cập nhật hạng 1 được làm tại chỗ bằng BLAS; mỗi cụm được theo dõi bằng điểm đầu và độ dài. Bản nhanh cho đúng kết quả như bản đơn giản nhưng nhanh hơn khoảng 20 lần.
