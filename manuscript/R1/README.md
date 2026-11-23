# R1 — bản sửa theo phản biện vòng 1 (STC-26-00649, SCHM)

Mọi thứ cho bản sửa nằm ở đây. **Không sửa file nào bên ngoài `manuscript/R1/`.** Dữ liệu và kết quả gốc chỉ được đọc.

| Thư mục | Nội dung |
|---|---|
| `notes/` | `KE_HOACH_R1.md` (kế hoạch đánh số từng bước), `REVIEW_R1_comments.md` (nguyên văn phản biện), `RESULTS_R1.md` (kết quả mới, tạo khi có) |
| `latex/` | `vs4-r1.tex` = bản thảo làm việc duy nhất của bản sửa; `vs4_submitted.tex` / `.pdf` = bản đã nộp (lưu để đối chiếu); `refs.bib`, `to_jcshm.py` |
| `figures/` | Hình dùng trong `latex/vs4-r1.tex` (`\graphicspath{{../figures/}}`) |
| `code/` | Bản chép của `feasibility/code`. Đường dẫn nằm trong `r1_paths.py`: đọc dữ liệu gốc, ghi vào `R1/results`, hình ra `R1/figures`. Script mới đặt tên `r1_*.py`. |
| `results/` | Kết quả mới, cùng bộ đệm HBTA chép từ bản gốc |
| `response/` | Thư trả lời phản biện: sửa nội dung trong `response_letter-r1.src.tex`, rồi chạy `python make_letter-r1.py` để dựng `response_letter-r1.tex` (các đoạn trích lấy nguyên văn từ `latex/vs4-r1.tex`, `\ref`/`\cite` đổi thành số) |
| `submission/` | Gói nộp bản sửa (chỉ dựng khi tác giả yêu cầu); `src/` chứa nguồn trang tiêu đề và cover letter |

Biên dịch bằng **LuaLaTeX** (chỗ sửa tô nền vàng bằng gói `lua-ul`): `cd latex && lualatex vs4-r1.tex && lualatex vs4-r1.tex`; thư trả lời: `cd response && python make_letter-r1.py && lualatex response_letter-r1.tex` (sau khi đã biên dịch bài, vì script đọc `vs4-r1.aux`). Bản sạch: trong `vs4-r1.tex` đổi dòng `\newcommand{\rev}[1]{\highLight[yellow]{#1}}` thành `\newcommand{\rev}[1]{#1}`.
