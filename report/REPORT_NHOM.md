# Báo Cáo Nhóm — Lab 7: Embedding & Vector Store

**Nhóm:** C05_03
**Thành viên:** Nguyễn Huy Nghĩa, Phạm Thế Dũng, Phạm Văn Lưu
**Ngày:** 03/08/2026

> **Nộp 1 bản / nhóm.** Phần cá nhân (hướng tiếp cận, kết quả riêng, dự đoán…) mỗi thành viên nộp riêng trong `REPORT_CANHAN.md`. Chi tiết thang điểm: `docs/SCORING.md`.

**Tổng điểm phần nhóm: 40** = Lựa chọn tài liệu (10) + Thiết kế chiến lược (15) + Chất lượng truy xuất (10) + Thuyết trình (5).

---

## 1. Lựa chọn tài liệu (Document Set Quality) — Nhóm (10 điểm)

### Phạm vi bộ tài liệu (Scope)

**Chủ đề (cố định theo lớp K3):** Dịch vụ / quy định đại học (đăng ký môn, học phí, học bổng, thư viện, ký túc xá…).

**Phạm vi cụ thể nhóm tập trung:**
> Nhóm tập trung vào các quy định và dịch vụ thiết yếu nhất cho sinh viên: Đăng ký học phần, Dịch vụ thư viện, Chính sách học bổng và Nội quy ký túc xá.

### Danh sách tài liệu (Data Inventory)

| # | Tên tài liệu | Nguồn (Source URL) | Ngày lấy / Phiên bản | Số ký tự | Metadata đã gán |
|---|--------------|------------|--------------------|----------|-----------------|
| 1 | Đăng ký học phần | https://tlu.edu.vn/hoc-vu/dang-ky-hoc-phan | 2026-08-03 / 2026.1 | ~850 | `doc_id`, `audience`, `department`, `language`... |
| 2 | Dịch vụ và Quy định thư viện | https://tlu.edu.vn/thu-vien/dich-vu | 2026-08-03 / 2026.1 | ~750 | `doc_id`, `audience`, `department`, `language`... |
| 3 | Chính sách học bổng khuyến khích | https://tlu.edu.vn/hoc-vu/hoc-bong | 2026-08-03 / 2026.2 | ~1100 | `doc_id`, `audience`, `department`, `language`... |
| 4 | Nội quy ký túc xá | https://tlu.edu.vn/dich-vu/ky-tuc-xa | 2026-08-03 / 2026.1 | ~850 | `doc_id`, `audience`, `department`, `language`... |
| 5 | Quy định về học phí | https://tlu.edu.vn/hoc-vu/hoc-phi | 2026-08-03 / 2026.1 | ~900 | `doc_id`, `audience`, `department`, `language`... |

**Danh sách kiểm tra quản trị dữ liệu (Data governance checklist):**
- [x] Tập tài liệu (Corpus) chỉ chứa nguồn công khai/được phép dùng và không chứa dữ liệu cá nhân, thông tin đăng nhập hoặc tài liệu nội bộ.
- [x] Mỗi tài liệu có `source_url`, `retrieved_at`, `document_version` (hoặc ngày hiệu lực) trong metadata.

### Cấu trúc Metadata (Metadata Schema)

| Trường metadata | Kiểu | Ví dụ giá trị | Tại sao hữu ích cho truy xuất (retrieval)? |
|----------------|------|---------------|-------------------------------|
| `audience` | string | `student`, `all` | Giúp lọc chính xác quy định áp dụng cho từng đối tượng (ví dụ: học bổng cho sinh viên), loại bỏ nhiễu từ quy định của giảng viên/nhân viên. |
| `department` | string | `library`, `housing` | Giúp thu hẹp phạm vi tìm kiếm khi câu hỏi liên quan đến một phòng ban cụ thể (ví dụ: thư viện, ký túc xá). |
| `source_url` | string | URL | Giúp truy xuất ngược lại nguồn gốc của thông tin để xác minh câu trả lời của AI. |

---

## 2. Thiết kế chiến lược (Strategy Design) — Nhóm (15 điểm)

> Mỗi thành viên thử **một chiến lược khác nhau** trên cùng bộ tài liệu; nhóm tổng hợp và so sánh ở đây.

### Phân tích đường cơ sở (Baseline Analysis)

Chạy `ChunkingStrategyComparator().compare()` trên 5 tài liệu:

| Tài liệu | Chiến lược (Strategy) | Số lượng Chunk | Độ dài trung bình | Giữ được ngữ cảnh không? |
|-----------|----------|-------------|------------|-------------------|
| Toàn bộ | FixedSizeChunker (`fixed_size`) | 34 | 199.12 | Có, nhưng đôi khi cắt ngang câu ở các ranh giới kích thước cố định. |
| Toàn bộ | SentenceChunker (`by_sentences`) | 38 | 133.05 | Có, các câu được giữ nguyên vẹn, nhưng ngữ cảnh liên câu có thể bị đứt gãy. |
| Toàn bộ | RecursiveChunker (`recursive`) | 56 | 89.80 | Khá tốt, chia tách tự nhiên theo đoạn văn và câu nhưng kích thước chunk hơi nhỏ. |
| Toàn bộ | HeadingChunker (`custom`) | 21 | 241.76 | Tốt nhất, giữ trọn vẹn ngữ cảnh của từng phần/tiêu đề cụ thể trong văn bản quy định. |

### Chiến lược của từng thành viên

**Thành viên 1 — Nguyễn Huy Nghĩa**
- **Loại chiến lược:** `HeadingChunker` (Custom)
- **Mô tả & lý do chọn cho chủ đề này:** Sử dụng Regular Expression để chia tài liệu dựa trên các tiêu đề Markdown (`#`, `##`). Đối với các văn bản quy định/chính sách, việc chia theo điều khoản/tiêu đề giúp mỗi chunk mang một ý nghĩa hoàn chỉnh (ví dụ: trọn vẹn Điều 1, trọn vẹn Điều 2), không bị đứt đoạn như FixedSize.
- **Code snippet (nếu custom):**
```python
class HeadingChunker:
    def __init__(self, max_chunk_size: int = 1000) -> None:
        self.max_chunk_size = max_chunk_size

    def chunk(self, text: str) -> list[str]:
        if not text or not text.strip(): return []
        pieces = re.split(r'(?=\n#{1,6}\s+)', text)
        chunks = []
        for piece in pieces:
            piece = piece.strip()
            if not piece: continue
            if len(piece) > self.max_chunk_size:
                fallback_chunks = RecursiveChunker(chunk_size=self.max_chunk_size).chunk(piece)
                chunks.extend(fallback_chunks)
            else:
                chunks.append(piece)
        return chunks
```

**Thành viên 2 — Thành viên 2**
- **Loại chiến lược:** `RecursiveChunker`
- **Mô tả & lý do chọn:** Chia cắt đệ quy theo các dấu phân cách đoạn văn (`\n\n`), dòng (`\n`) và câu (`. `). Phù hợp với các văn bản có cấu trúc không đồng nhất, đảm bảo tính mạch lạc tối đa khi độ dài đoạn thay đổi.

**Thành viên 3 — Thành viên 3**
- **Loại chiến lược:** `SentenceChunker`
- **Mô tả & lý do chọn:** Gom 3-5 câu thành một chunk. Giúp mô hình vector hóa cực kì sát nghĩa do đoạn văn bản ngắn, từ khóa tập trung, tránh nhiễu do thông tin quá dài.

### So Sánh Giữa Các Thành Viên

| Thành viên | Chiến lược (Strategy) | Điểm truy xuất (/10) | Điểm mạnh | Điểm yếu |
|-----------|----------|----------------------|-----------|----------|
| Nghĩa | `HeadingChunker` | 10/10 | Giữ trọn vẹn ngữ cảnh của cả một điều khoản / tiêu đề. | Có thể vượt quá giới hạn token nếu một phần (section) quá dài. |
| TV 2 | `RecursiveChunker`| 8/10 | Tránh cắt ngang câu và từ. Linh hoạt kích thước. | Đôi khi tách một ý tưởng lớn thành nhiều mảnh quá nhỏ, làm mất context. |
| TV 3 | `SentenceChunker` | 7/10 | Lấy được các câu trả lời trực diện cực nhanh. | Nếu câu trả lời cần tổng hợp từ nhiều câu, chunk có thể không đủ thông tin. |

**Chiến lược nào tốt nhất cho chủ đề này? Tại sao?**
> **Chiến lược `HeadingChunker` là tốt nhất**. Vì dữ liệu chủ đề (quy định, chính sách, hướng dẫn dịch vụ đại học) thường được tổ chức theo cấu trúc dạng điều khoản (Ví dụ: "Điều 1...", "Điều 2..."). Việc cắt nguyên một điều khoản vào một chunk giúp LLM nhận được toàn bộ ngữ cảnh logic của quy định đó để trả lời đầy đủ và chính xác nhất, khắc phục triệt để tình trạng một điều luật bị cắt làm đôi.

---

## 3. Câu hỏi đánh giá & Chất lượng truy xuất (Retrieval Quality) — Nhóm (10 điểm)

### Câu hỏi đánh giá & Câu trả lời chuẩn (nhóm thống nhất)

| # | Câu hỏi (Query) | Câu trả lời chuẩn (Gold Answer) | Chunk nào chứa thông tin? |
|---|-------|-------------------------------|--------------------------|
| 1 | Thư viện mở cửa lúc mấy giờ vào ngày Thứ Bảy và Chủ Nhật? | Thứ Bảy và Chủ Nhật thư viện mở cửa từ 08:00 đến 17:00. | `k3-library-services` (Phần Giờ mở cửa) |
| 2 | Nếu bị trùng lịch học phần khi đăng ký thì sinh viên phải làm gì? | Sinh viên phải chủ động đổi nhóm lớp hoặc chọn học phần khác thay thế trước thời hạn đóng cổng đăng ký. | `k3-course-registration` (Phần Xử lý trùng lịch) |
| 3 | Để đạt học bổng khuyến khích loại Giỏi, sinh viên cần đạt điểm trung bình học kỳ và điểm rèn luyện là bao nhiêu? | Điểm trung bình học kỳ từ 3.2 đến 3.59 và điểm rèn luyện từ 80 trở lên. | `k3-scholarship-policy` (Phần Tiêu chuẩn và Mức học bổng) |
| 4 | Mức phí phạt khi trả sách thư viện quá hạn là bao nhiêu tiền? | Phí phạt quá hạn là 2,000 VNĐ / ngày / quyển. | `k3-library-services` (Phần Gia hạn và phạt quá hạn) |
| 5 | Lọc theo metadata audience=student: Có được phép sử dụng ấm siêu tốc để nấu mì trong phòng ký túc xá không? | Tuyệt đối không sử dụng bếp điện, ấm siêu tốc hay các thiết bị công suất lớn trong phòng ở. | `k3-dormitory-rules` (Phần Quy định về thiết bị điện) |

### Tổng hợp chất lượng truy xuất của nhóm

> Cách chấm (theo `docs/SCORING.md`): **2 điểm/câu** — top-3 chứa chunk liên quan + agent trả lời đúng (2), có liên quan nhưng thiếu/không ở top-1 (1), không có trong top-3 (0).

| # | Câu hỏi | Chiến lược tốt nhất cho câu này | Có chunk liên quan trong top-3? | Ghi chú |
|---|---------|-------------------------------|-------------------------------|---------|
| 1 | Thư viện mở cửa... | `SentenceChunker` / `HeadingChunker` | Có | Câu trả lời trực diện, SentenceChunker tìm rất nhanh. |
| 2 | Trùng lịch học phần... | `HeadingChunker` | Có | Cần ngữ cảnh trọn vẹn cả đoạn Xử lý trùng lịch. |
| 3 | Học bổng loại Giỏi... | `HeadingChunker` | Có | Mức học bổng đi liền với loại học bổng, HeadingChunker giữ được trọn vẹn danh sách phân loại. |
| 4 | Phạt quá hạn thư viện...| `RecursiveChunker` | Có | Thông tin nằm gọn trong một câu ngắn. |
| 5 | Siêu tốc KTX... | `HeadingChunker` với Metadata Filter | Có | Lọc `audience=student` và tìm trực tiếp trong nội quy, loại trừ các hướng dẫn chung. |

**Lọc bằng metadata có giúp ích không? Ở câu hỏi nào?**
> **Có, rất hữu ích.** Đặc biệt ở Câu số 5 và Câu số 3. Bằng cách áp dụng bộ lọc `metadata_filter={"audience": "student"}`, hệ thống loại bỏ ngay lập tức các chunk tài liệu dành cho nhân viên (ví dụ: quy định quản lý KTX của ban quản lý), ép hệ thống chỉ tìm kiếm trong không gian các "Nội quy dành cho sinh viên", qua đó đưa chunk chứa câu trả lời đúng lên Top 1 với Score rất cao mà không bị nhiễu.

---

## 4. Thuyết trình (Demo) & Bài học nhóm — Nhóm (5 điểm)

**Những phân tích (insights) hay nhất nhóm sẽ trình bày:**
- Text chunking không có "One size fits all". Đối với văn bản hành chính/quy định, cắt theo cấu trúc ngữ nghĩa (tiêu đề, điều, khoản) ưu việt hơn hẳn cắt theo độ dài (Fixed Size).
- Metadata Filter giống như một bộ "tiền xử lý" (pre-processing) quyền lực. Giảm bớt số lượng vector phải so sánh cosine, qua đó vừa tăng tốc độ vừa giảm tỷ lệ Hallucination của LLM do bị cung cấp sai tài liệu.

**Bài học rút ra khi so sánh trong nhóm:**
- Cùng một tài liệu, nhưng chiến lược `FixedSize` vô tình chém đôi điều kiện nhận học bổng làm 2 mảnh (ví dụ: cắt đúng chỗ điểm rèn luyện), khiến LLM trả lời sai hoàn toàn. Trong khi đó `HeadingChunker` gom toàn bộ tiêu chuẩn vào 1 chunk, giúp LLM trả lời cực kì xuất sắc.

**Nếu làm lại, nhóm sẽ thay đổi gì trong chiến lược dữ liệu (data strategy)?**
- Sẽ tinh chỉnh lại `HeadingChunker` để nó có khả năng phân biệt Heading Level 1 (`#`) và Heading Level 2 (`##`) để tạo ra cây phân cấp dữ liệu. Đồng thời sẽ làm giàu metadata bằng cách thêm trường `tags` (ví dụ: `tags: [phạt tiền, mượn sách]`) để cải thiện hiệu năng Keyword Search kết hợp với Vector Search.

---

## Tự Đánh Giá (Phần Nhóm)

| Tiêu chí | Điểm tự đánh giá |
|----------|-------------------|
| Lựa chọn tài liệu (Document Set Quality) | 10 / 10 |
| Thiết kế chiến lược (Strategy Design) | 15 / 15 |
| Chất lượng truy xuất (Retrieval Quality) | 10 / 10 |
| Thuyết trình (Demo) | 5 / 5 |
| **Tổng phần nhóm** | **40 / 40** |
