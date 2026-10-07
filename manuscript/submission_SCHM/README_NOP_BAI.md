# Bộ hồ sơ nộp Structural Control and Health Monitoring (SCHM, Wiley)

*Cập nhật 07/10/2026: bản thảo sau lượt rà soát cuối; 10 hình; gói code bổ sung lấy từ git.*

**Về tạp chí** (nguồn: DOAJ cập nhật 17/09/2026, trang tạp chí, các trang tổng hợp chỉ số):
- WoS / SCIE, JCR Q1 ở Construction & Building Technology, Engineering Civil, Instruments & Instrumentation; impact factor khoảng 5.
- **Truy cập mở hoàn toàn** (từ 2023, giấy phép CC BY): **có phí đăng bài (APC) tối đa 2 740 USD**. Wiley **tự động giảm 50%** khi tác giả liên hệ có đơn vị ở Việt Nam → khoảng **1 370 USD**. Phí chỉ thu **sau khi bài được nhận**.
- Phản biện một chiều ẩn danh (single-anonymous); khoảng 55 ngày đến quyết định đầu tiên; khoảng 18 tuần từ nộp đến xuất bản; tỉ lệ nhận khoảng 32%.
- Bài dài không quá khoảng 25 trang tạp chí; không nhận bài hai phần. Bản thảo hiện tại 27 trang khổ A4, chữ 11 pt, hình nằm trong bài, kể cả tài liệu tham khảo và phụ lục; khi dàn trang hai cột của tạp chí sẽ ngắn hơn nhiều, nằm trong giới hạn.
- **Chưa có bài nào khác của chương trình nộp SCHM** (kiểm 05/10/2026). FT2 từng ghi SCHM là tạp chí dự định → khi đến lượt FT2 cần chọn tạp chí khác, hoặc chờ VS4 có kết quả.

**Bản thảo gốc duy nhất** là `manuscript/latex/vs4.tex`. Thư mục này chỉ chứa bản sao để nộp: sửa gì thì sửa ở `vs4.tex` (hoặc `src/` cho trang tiêu đề và thư), rồi chạy lại:

```
python make_submission.py
```

## Nội dung thư mục

| Thư mục / file | Dùng để làm gì khi nộp |
|---|---|
| `01_Manuscript/vs4.pdf` | Bản thảo đầy đủ, hình nằm trong bài |
| `01_Manuscript/vs4.tex` + `fig*.png` | File nguồn LaTeX (biên dịch độc lập được trong thư mục này; đã bỏ mục lục và các ghi chú TODO) |
| `SCHM_source_files.zip` | Gói file nguồn (tex + hình) để tải lên một lần nếu hệ thống cho phép |
| `02_Figures/Fig1.tif` … `Fig10.tif` | Hình rời, 600 dpi |
| `03_Title_Page/title_page.pdf` | Trang tiêu đề: tác giả, đơn vị, email, ORCID, Acknowledgements, các khai báo |
| `04_Cover_Letter/cover_letter.pdf` | Thư gửi Editor-in-Chief của SCHM |
| `05_Supplementary/ESM_1_code.zip` | (Tuỳ chọn) Online Resource 1: toàn bộ code (`feasibility/code`) và file kết quả (`feasibility/results`) lấy bằng `git archive` từ bản đã commit, kèm README tiếng Anh. Không chứa ghi chú nội bộ, bản nháp, `un_use/` hay dữ liệu thô |
| `make_submission.py` | Script đóng gói lại từ bản thảo gốc |

## Bản thảo đã có sẵn những mục Wiley thường yêu cầu

- Tóm tắt 249 từ; 6 từ khoá.
- Các khai báo: Funding, Competing interests (Conflict of interest), Author contributions, Data availability, Code availability, Use of AI tools (chỉ trên trang tiêu đề).
- Trang tiêu đề có ORCID của hai tác giả.
- Tài liệu tham khảo đánh số, có DOI; 65 tài liệu. *(Kiểu trình bày hiện là kiểu Springer từ lần chuẩn bị cho JCSHM; Wiley thường chấp nhận bất kỳ kiểu thống nhất nào ở lần nộp đầu và chuẩn hoá khi dàn trang. Nếu hệ thống yêu cầu kiểu riêng, sửa trong `manuscript/latex/to_jcshm.py`, hàm `sp_entry`, rồi chạy `python to_jcshm.py --bib-only`.)*

## ⚠️ Cần anh/chị xác nhận hoặc bổ sung trước khi nộp

1. **Kinh phí APC khoảng 1 370 USD** (sau khi giảm 50%): ai chi trả (cá nhân, trường, đề tài). Nếu có tài trợ cho bài, ghi vào mục Funding.
2. **Funding:** đang ghi "không nhận tài trợ". Nếu có đề tài hoặc quỹ, sửa trong `vs4.tex`, `src/title_page.tex`, `src/cover_letter.tex`, và khai trong hệ thống.
3. **Đóng góp tác giả (CRediT):** Chung (ý tưởng, phương pháp, phần mềm, phân tích, viết bản thảo), Thành (hướng dẫn, kiểm chứng, góp ý). Kiểm lại.
4. **Đồng ý của đồng tác giả:** gửi bản PDF cho thầy Thành duyệt trước khi nộp.
5. **Hướng dẫn tác giả chính thức của SCHM** (trang Wiley chặn truy cập tự động): mở <https://onlinelibrary.wiley.com/page/journal/schm/homepage/author-guidelines> để kiểm lại giới hạn và định dạng trước khi bấm nộp.
6. **Người phản biện đề xuất** (tuỳ chọn): nếu muốn, cần email cơ quan của từng người.
7. **Không nộp VS3 và FT2** vào SCHM trong lúc VS4 đang phản biện ở đây.

Đã xong: khai báo dùng AI (04/10/2026); link GitHub trong Code availability (repo để private, công khai khi bài được nhận); ORCID (Chung Truong Thanh 0000-0002-0103-9295; Thanh Bui Tien 0000-0002-4001-9246).

## Các bước trên hệ thống

1. Vào trang tạp chí <https://onlinelibrary.wiley.com/journal/schm>, bấm **Submit an article** (hệ thống nộp bài của Wiley); đăng nhập hoặc tạo tài khoản.
2. Chọn loại bài *Research Article*, dán tiêu đề, tóm tắt (lấy từ `vs4.pdf`) và 6 từ khoá.
3. Khai tác giả đúng thứ tự: **Chung Truong Thanh** (corresponding, chungtt@ntu.edu.vn; UTC và Nha Trang University; ORCID 0000-0002-0103-9295) – **Thanh Bui Tien** (UTC; btthanh@utc.edu.vn; ORCID 0000-0002-4001-9246).
4. Tải lên: bản thảo (`vs4.pdf` và file nguồn `vs4.tex` + hình, hoặc `SCHM_source_files.zip`), hình rời `Fig1–10.tif`, trang tiêu đề, cover letter, và (tuỳ chọn) `ESM_1_code.zip`.
5. Khai Funding, Conflict of interest, Data availability trong các ô của hệ thống, khớp với bản thảo.
6. Ở bước thanh toán hoặc thoả thuận phí: đơn vị của tác giả liên hệ ở Việt Nam → hệ thống tự áp mức giảm 50%; kiểm lại con số trước khi xác nhận.
7. Kiểm bản PDF hệ thống tạo ra, rồi nộp.
