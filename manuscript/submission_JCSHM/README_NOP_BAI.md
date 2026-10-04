# Bộ hồ sơ nộp Journal of Civil Structural Health Monitoring (JCSHM)

*Tạo ngày 04/10/2026. Tạp chí: Springer / ISHMII, JCR Q1, phản biện một chiều ẩn danh (single-blind). Nộp theo dạng thường (subscription), **không chọn Open Access** thì không mất phí.*

**Bản thảo gốc duy nhất** là `manuscript/latex/vs4.tex`. Thư mục này chỉ chứa bản sao để nộp: sửa gì thì sửa ở `vs4.tex` (hoặc `src/` cho trang tiêu đề và thư), rồi chạy lại:

```
python make_submission.py
```

## Nội dung thư mục

| Thư mục / file | Dùng để làm gì khi nộp |
|---|---|
| `01_Manuscript/vs4.pdf` | Bản thảo đầy đủ (22 trang), hình nằm trong bài như hướng dẫn yêu cầu |
| `01_Manuscript/vs4.tex` + `fig*.png` | File nguồn sửa được (bắt buộc). Biên dịch độc lập được trong thư mục này |
| `JCSHM_source_files.zip` | Gói file nguồn (tex + hình) để tải lên một lần nếu hệ thống cho phép |
| `02_Figures/Fig1.tif` … `Fig6.tif` | Hình rời, 600 dpi, đặt tên đúng quy định "FigN" |
| `03_Title_Page/title_page.pdf` | Trang tiêu đề: tác giả, đơn vị, email liên hệ, ORCID, Acknowledgements, Statements and Declarations |
| `04_Cover_Letter/cover_letter.pdf` | Thư gửi Editor-in-Chief |
| `05_Supplementary/ESM_1_code.zip` | (Tuỳ chọn) mã phân tích, nộp dạng "Online Resource 1". Nếu nộp thì nên sửa câu Code availability trong bài thành "provided as Online Resource 1" |
| `make_submission.py` | Script đóng gói lại từ bản thảo gốc |

## Đã làm theo hướng dẫn của JCSHM

- Tóm tắt 228 từ (giới hạn 150–250), 6 từ khoá (giới hạn 4–6).
- Mục **Statements and Declarations** trước tài liệu tham khảo (Funding, Competing interests, Author contributions, Data availability, Code availability). Thiếu mục này bài bị trả về.
- Acknowledgements chuyển sang trang tiêu đề.
- Trích dẫn số [n]; danh mục kiểu Springer (Họ + chữ cái đầu, năm trong ngoặc, DOI dạng link đầy đủ); 57 tài liệu.
- Bài đồng hành VS3 chưa công bố: **chỉ nhắc trong văn bản, không đưa vào danh mục** (quy định của Springer); có nói rõ trong cover letter để minh bạch.
- Chú thích hình dạng "**Fig. 1** …", không dấu chấm cuối; bỏ tiêu đề nằm bên trong Fig. 2 và Fig. 5.
- Tiêu đề mục đánh số thập phân, không quá ba cấp.

## ⚠️ Cần anh/chị xác nhận hoặc bổ sung trước khi nộp

1. **Khai báo dùng AI (quan trọng).** Chính sách của Springer: dùng mô hình ngôn ngữ lớn (LLM) để *soạn nội dung* phải được ghi rõ trong phần Methods; chỉ dùng AI để *biên tập câu chữ* (copy editing) thì không cần khai. Bản thảo này được soạn với sự hỗ trợ đáng kể của AI (dàn ý, viết đoạn văn, mã phân tích), nên cần quyết định cách khai báo. Gợi ý một câu đặt cuối mục 3 hoặc mục 4:
   > *"A large language model (Claude, Anthropic) was used to assist with code development, drafting and language editing; the authors designed the study, checked all analyses and results, revised the text and take full responsibility for the content."*
   Trong `vs4.tex` có dòng ghi chú `% TODO (authors): Springer policy ...` để nhắc chỗ này.
2. **ORCID** của hai tác giả: đang để "[to be added]" trong trang tiêu đề.
3. **Funding:** đang ghi "không nhận tài trợ". Nếu có đề tài hoặc quỹ, sửa trong `vs4.tex`, `src/title_page.tex`, `src/cover_letter.tex`, và khai trong hệ thống nộp bài.
4. **Đóng góp tác giả (CRediT):** đang phân là Chung (ý tưởng, phương pháp, phần mềm, phân tích, viết bản thảo) và Thành (hướng dẫn, kiểm chứng, góp ý chỉnh sửa). Kiểm lại.
5. **Đồng ý của đồng tác giả:** tạp chí coi việc nộp là đã có sự đồng ý của tất cả tác giả; nên gửi bản PDF cho thầy Thành duyệt trước.
6. **Người phản biện đề xuất** (tuỳ chọn): nếu muốn đề xuất, cần email cơ quan của từng người.
7. **Không nộp VS3** vào JCSHM trong lúc VS4 đang phản biện ở đây.

## Các bước trên hệ thống

1. Vào hệ thống nộp bài **Editorial Manager** của JCSHM: <https://www.editorialmanager.com/cshm> (cũng là đích của nút "Submit your manuscript" trên <https://link.springer.com/journal/13349>). Đăng nhập, hoặc đăng ký tài khoản Editorial Manager mới cho tạp chí này (tài khoản riêng, không dùng chung tài khoản Springer).
2. Chọn loại bài *Original Article*, dán tiêu đề, tóm tắt (lấy từ `vs4.pdf`) và 6 từ khoá.
3. Khai tác giả theo đúng thứ tự: **Chung Truong Thanh** (corresponding, chungtt@ntu.edu.vn; UTC và Nha Trang University) – **Thanh Bui Tien** (UTC).
4. Tải lên: bản thảo (`vs4.pdf` và file nguồn `vs4.tex` + hình hoặc `JCSHM_source_files.zip`), các hình rời `Fig1–6.tif`, trang tiêu đề, cover letter, và (tuỳ chọn) `ESM_1_code.zip`.
5. Khai Funding, Competing interests, Data availability trong các ô của hệ thống, khớp với mục Statements and Declarations.
6. Ở bước chọn hình thức xuất bản: **chọn dạng thường, không chọn Open Access** (Open Choice mất phí).
7. Kiểm bản PDF hệ thống tạo ra, rồi nộp.
