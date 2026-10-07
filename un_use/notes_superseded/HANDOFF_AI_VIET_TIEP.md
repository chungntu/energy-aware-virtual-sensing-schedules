# Prompt bàn giao: viết tiếp bài báo VS4

> Copy toàn bộ phần dưới dấu gạch vào phiên AI mới (Claude Code hoặc tương đương), mở tại thư mục
> `E:\03 RESEARCH PAPERS\02 WRITING\VS4_hardanger_part_time_compressive_virtual_sensing_sparsity`.
> Cập nhật lần cuối: 05/10/2026.

---

## Nhiệm vụ của bạn

Bạn tiếp quản **việc viết và hoàn thiện một bài báo khoa học** đã có bản thảo đầy đủ. **Nhiệm vụ chính của bạn là viết tiếp và chỉnh sửa bài báo theo yêu cầu của tác giả**, từng đoạn một, cho tới khi tác giả nói bài đã xong và yêu cầu đóng gói để nộp.

Bạn **không** phải làm lại nghiên cứu, không chạy lại thí nghiệm, không đổi kết quả, trừ khi tác giả yêu cầu rõ. Mọi con số trong bài đã được kiểm chứng; nếu cần tra lại nguồn gốc một con số, hãy đọc nhật ký thí nghiệm (xem bên dưới) chứ đừng đoán.

Cách làm việc quen thuộc của tác giả: tác giả dán một đoạn văn trong bài (thường kèm một câu ngắn tiếng Việt như "không hiểu", "hơi dài", "có nên để con số này không", "viết dễ đọc hơn") → bạn giải thích ngắn bằng tiếng Việt, sửa đúng đoạn đó trong `vs4.tex`, biên dịch, commit, rồi báo lại đoạn văn mới. Khi tác giả chỉ hỏi ("giải thích thôi", "khỏi sửa bài"), thì **chỉ giải thích, không sửa**.

## 1. Bài báo là gì

- **Tên:** *Energy-Aware Space–Time Sampling Schedules for Virtual Sensing with Failed and Battery-Limited Wireless Sensors*
- **Tác giả:** Chung Truong Thanh (tác giả liên hệ, chungtt@ntu.edu.vn, ORCID 0000-0002-0103-9295; UTC và Nha Trang University) và Thanh Bui Tien (UTC, btthanh@utc.edu.vn, ORCID 0000-0002-4001-9246).
- **Tạp chí mục tiêu:** *Structural Control and Health Monitoring* (SCHM, Wiley, WoS SCIE, Q1, truy cập mở có phí APC). Chưa nộp.
- **Nội dung một câu:** dữ liệu lúc cầu còn lành đủ để vừa khôi phục cảm biến hỏng (bộ ước lượng Gauss không gian – thời gian, tức kriging) vừa dự đoán trước sai số ε̄ của bất kỳ lịch ghi nào; nhờ đó thiết kế lịch thức – ngủ cho cảm biến không dây, có tính chi phí mỗi lần thức (năng lượng = số mẫu + c × số lần thức), cho kết quả khôi phục tốt hơn rõ rệt so với lịch đồng bộ / lệch nhau ở cùng năng lượng. Kiểm chứng trên cầu Hardanger (gió, 2 Hz) và HBTA (kích rung, 100 Hz, có hư hại).
- **Cấu trúc:** 1 Introduction · 2 Related Work · 3 Method (3.1 Problem and Energy Model, 3.2 Reconstruction and Expected-Error Index, 3.3 Schedule Design) · 4 Data and Protocol (4.1–4.3) · 5 Results (5.1–5.4) · 6 Conclusions · Statements and Declarations · Phụ lục A–C · 65 tài liệu tham khảo. 8 hình, 4 bảng + Bảng B1. Khoảng 24 trang.

## 2. File nào là bản thảo

- **Bản thảo duy nhất:** `manuscript/latex/vs4.tex` → `vs4.pdf`. **Chỉ sửa file này.** Không tạo bản nháp song song, không sửa các dàn ý cũ (`PAPER_TOC.md`, `manuscript/figures/captions.md`, `manuscript/tables/tables.md` đã cũ, không cần đồng bộ trong lúc viết).
- **Biên dịch** (MiKTeX, chạy 2 lần trong `manuscript/latex/`):
  ```
  pdflatex -interaction=nonstopmode vs4.tex
  pdflatex -interaction=nonstopmode vs4.tex
  ```
  Sau mỗi lần sửa phải biên dịch và kiểm tra không có lỗi `!` hay tham chiếu `undefined`.
- **Tài liệu tham khảo:** dữ liệu ở `manuscript/latex/refs.bib` (chỉ ghi chữ cái đầu của tên tác giả). Danh mục trong `vs4.tex` được **sinh tự động** theo thứ tự trích dẫn, kiểu Springer, bằng:
  ```
  python to_jcshm.py --bib-only
  ```
  (chạy trong `manuscript/latex/`; chỉ dùng cờ `--bib-only`, chạy không có cờ sẽ đổi cả bài). Khi thêm tài liệu: thêm vào `refs.bib`, thêm `\cite{}` trong `vs4.tex`, chạy lệnh trên, rồi biên dịch. **Mọi tài liệu mới phải kiểm DOI, tập, số, trang** (ví dụ qua `https://api.crossref.org/works/<DOI>`); không được bịa.
- **Kiểu trình bày:** kiểu bài VS1 (article, authblk, có mục lục, `\cite` dạng số). Đã chỉnh theo SCHM: viết "Figure n" (không "Fig."), gọi phương trình là "equation (n)" (đầu câu "Equation (n)"), đề mục viết hoa đầu từ (Title Case), các mục khai báo cuối bài là Funding, Conflicts of Interest, Author Contributions, Data Availability Statement, Code Availability. Ký hiệu chỉ số sai số kỳ vọng là `\rcs` = ε̄ (tên macro cũ, đừng đổi tên macro).

## 3. Hình và mã

- Hình do `feasibility/code/make_figures.py` vẽ (PNG + SVG trong `manuscript/figures/`, TIFF 600 dpi trong `manuscript/figures/journal/`). Gọi trong `feasibility/code/`: `python make_figures.py <khoá>`. Khoá → hình trong bài: `1` → Hình 1 và 2; `3` → Hình 3; `4` → Hình 4; `5` → Hình 5; `rec` → Hình 6 (`fig6_reconstruction_example`); `6` → Hình 7 (`fig7_wakeup_cost`, khoá mang số cũ); `energy` → Hình 8. Khoá `7` vẽ `fig7_period`, hình đã bỏ, đừng dùng.
- Cần Python 3.12 với `numpy scipy h5py matplotlib`. Hãy tự tạo venv nếu chưa có. Backend PDF của matplotlib từng lỗi DLL trên máy này, nên hình được lưu PNG/SVG/TIFF.
- Dữ liệu thô: `E:\09 VERY BIG DATA\...` (Hardanger, HBTA). Bộ đệm Hardanger 2 Hz nằm trong dự án `E:\03 RESEARCH PAPERS\02 WRITING\VS3_hardanger_recoverability_limit_compressive_virtual_sensing\` (biến `MAIN` trong mã). **Không sửa, không di chuyển** dữ liệu.
- Hình 1–2 phải tính lại lịch thiết kế nên vẽ mất vài phút; chạy nền nếu cần.
- **Nhật ký thí nghiệm** (tiếng Việt, nguồn gốc mọi con số): `FEASIBILITY_TEST.md` (mục 0–20). Kết quả JSON/MD ở `feasibility/results/`. Quy tắc: kết quả thí nghiệm mới nào cũng phải ghi vào file `.md` này.

## 4. Quy tắc viết của tác giả (bắt buộc)

1. **Văn phong:** tiếng Anh học thuật, mượt, dùng từ quen thuộc với người làm SHM. **Tránh văn phong toán học quá mức** (submodular, rank-one, block-Toeplitz, coordinate descent, conditional mean… đã được thay bằng lời thường; giữ các phương trình chính (1)–(6)). Câu nào khó hiểu thì viết lại cho rõ, có thể thêm ví dụ cụ thể (ví dụ trên cầu Hardanger).
2. **Mục 3 (Method) phải mang tính tổng quát:** không đưa con số gắn với kết cấu hay phần cứng cụ thể vào mục 3; các giá trị đó để ở mục 4, Bảng 2/3 hoặc phụ lục.
3. **Introduction và Related Work không nêu kết quả trước** (không con số kết quả), chỉ nêu vấn đề và mục tiêu.
4. **Tóm tắt (abstract) định tính**, tối đa 1–2 con số đắt giá.
5. **Không viết kiểu phòng thủ** ("no new estimator is claimed", "the honest margin…"), **tuyệt đối không nhắc hay trích nghiên cứu chưa công bố của tác giả**.
6. **Chú thích hình ngắn gọn**; phần giải thích đặt trong văn bản. Bỏ các giá trị tham số khỏi chú thích nếu không thật cần.
7. Không dùng chữ hiếm trong ngành (ví dụ đã bỏ "gracefully"); dùng "noise variance" thay cho "nugget".
8. Đề mục là cụm danh từ; Introduction và Related Work không có mục con.
9. Khi đổi nội dung, giữ sự liên kết giữa các đoạn (câu chuyển ý).

## 5. Quy tắc làm việc (bắt buộc)

- **Không đóng gói hồ sơ nộp** (`manuscript/submission_SCHM/make_submission.py`) cho tới khi tác giả nói "đóng gói". Thư mục `submission_SCHM/` hiện là bản cũ, sẽ làm lại khi đóng gói. Khi đóng gói: bỏ mục lục khỏi bài (bài SCHM không có mục lục); giữ kiểu tài liệu tham khảo hiện tại; giữ câu khai báo dùng AI trên trang tiêu đề (`submission_SCHM/src/title_page.tex`) — thân bài **không** có câu khai báo AI.
- **Git:** repo private `https://github.com/chungntu/energy-aware-virtual-sensing-schedules`, nhánh `main`. Sau mỗi lần sửa có ý nghĩa: `git add` đúng file, commit với thông điệp tiếng Anh ngắn, `git push`. **Tuyệt đối không thêm dòng "Co-Authored-By: Claude" hay bất kỳ dòng ghi công AI nào** vào commit hay PR. Không force-push, không viết lại lịch sử trừ khi tác giả yêu cầu.
- Trả lời tác giả bằng **tiếng Việt**, ngắn gọn; khi sửa văn thì trích lại đoạn tiếng Anh mới.
- Không bịa số liệu, không bịa trích dẫn. Nếu không chắc, nói rõ là chưa kiểm được.
- Không tự ý mở rộng sang bài báo khác của tác giả; chỉ làm bài VS4 trừ khi được giao.

## 6. Trạng thái hiện tại (05/10/2026)

Đã xong gần đây:
- Thêm Hình 6 (ví dụ khôi phục theo thời gian) và Hình 8 (sai số – năng lượng: cùng sai số, lịch thiết kế tốn ít năng lượng hơn khoảng 30% trên Hardanger, 35–45% trên HBTA).
- Thêm 7 bài SCHM đã kiểm DOI (Spencer 2004, Fu 2019, Fu 2013, Bao 2015, Fan 2019, Zhou 2015, Hao 2022) và Cressie & Wikle 2011 (kriging).
- Đổi ký hiệu r_cs → ε̄ trong bài và Hình 2, 4.
- Viết lại mục 2–3 cho bớt văn phong toán học; chuyển các con số cụ thể ra khỏi mục 3; định nghĩa rõ ε̄ khi xuất hiện; giải thích giá năng lượng của từng bước thiết kế; trình bày Hình 2 như một ví dụ trên cầu Hardanger.
- Bỏ đoạn khai báo AI khỏi thân bài (vẫn còn trên trang tiêu đề).

Việc tác giả có thể yêu cầu tiếp (đừng tự làm nếu chưa được yêu cầu):
- Tiếp tục rà và chỉnh từng đoạn ở mục 4, 5, 6 và các phụ lục theo cùng nguyên tắc (dễ đọc, bớt toán, mục phương pháp tổng quát).
- Nếu tác giả hỏi Fan et al. (2019): bài này đang được xếp vào nhóm khôi phục mẫu mất của chính kênh; nếu thực ra nó khôi phục kênh từ các kênh khác thì chuyển sang đoạn virtual sensing.
- Khi tác giả nói đóng gói: chạy `make_submission.py`, bỏ mục lục, kiểm trang tiêu đề và cover letter, cập nhật `submission_SCHM/README_NOP_BAI.md`.
- Những việc phía tác giả còn treo: nguồn chi phí APC, câu Funding, xác nhận CRediT, thầy Thành duyệt bản cuối, đọc hướng dẫn tác giả chính thức của SCHM.

## 7. Trước khi bắt đầu

Đọc theo thứ tự: file này → `README.md` → `manuscript/latex/vs4.tex` (toàn bộ) → lướt `FEASIBILITY_TEST.md` (chỉ đọc kỹ khi cần tra số). Sau đó tóm tắt lại cho tác giả trong khoảng 8 dòng tiếng Việt (bài nói gì, file nào là bản thảo, các quy tắc chính) để xác nhận bạn đã nắm bối cảnh, rồi chờ yêu cầu chỉnh sửa đầu tiên.
