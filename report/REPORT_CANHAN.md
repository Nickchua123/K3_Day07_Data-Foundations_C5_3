# Báo Cáo Cá Nhân — Lab 7: Embedding & Vector Store

**Họ tên:** Nguyễn Huy Nghĩa - 2A202601943
**Nhóm:** C05_03 
**Ngày:** 03/08/2026  

> **Nộp 1 bản / sinh viên.** Phần nhóm (lựa chọn tài liệu, thiết kế chiến lược, bộ câu hỏi đánh giá, demo) nộp chung 1 bản trong `REPORT_NHOM.md`. Chi tiết thang điểm: `docs/SCORING.md`.

**Tổng điểm phần cá nhân: 60** = Khởi động (5) + Hướng tiếp cận (10) + Hoàn thiện code (30) + Dự đoán độ tương tự (5) + Kết quả truy xuất của tôi (10).

---

## 1. Khởi động (Warm-up) — Cá nhân (5 điểm)

### Độ tương tự Cosine (Cosine Similarity) (Bài tập 1.1)

**Độ tương tự cosine cao (High cosine similarity) nghĩa là gì?**
> Độ tương tự Cosine cao (tiệm cận 1.0) nghĩa là hai véc-tơ biểu diễn văn bản hướng về cùng một phía trong không gian đa chiều, cho thấy hai đoạn văn bản có mức độ tương đồng cao về mặt ý nghĩa/ngữ cảnh, bất kể độ dài ngắn của hai câu đó.

**Ví dụ có độ tương tự CAO:**
- Câu A: Sinh viên có thể đăng ký học phần trực tuyến qua cổng thông tin đào tạo của trường.
- Câu B: Việc đăng ký môn học được thực hiện trên hệ thống portal học vụ dành cho sinh viên.
- Tại sao tương đồng: Cả hai câu đều diễn đạt cùng một hành động (đăng ký môn học/học phần) qua kênh trực tuyến (portal/cổng thông tin), chỉ thay đổi từ ngữ đồng nghĩa.

**Ví dụ có độ tương tự THẤP:**
- Câu A: Sinh viên có thể đăng ký học phần trực tuyến qua cổng thông tin đào tạo của trường.
- Câu B: Ký túc xá có phòng gym và sân bóng rổ miễn phí cho sinh viên nội trú.
- Tại sao khác: Câu A nói về quy trình đăng ký môn học, còn Câu B nói về cơ sở vật chất thể thao của ký túc xá. Hai chủ đề hoàn toàn khác nhau.

**Tại sao độ tương tự cosine (cosine similarity) được ưu tiên hơn khoảng cách Euclid (Euclidean distance) cho text embeddings?**
> Khoảng cách Euclid bị ảnh hưởng mạnh bởi độ dài véc-tơ (văn bản dài chứa nhiều từ sẽ có véc-tơ độ dài lớn hơn), dẫn đến hai đoạn văn cùng chủ đề nhưng độ dài khác nhau vẫn có khoảng cách Euclid xa nhau. Ngược lại, Cosine Similarity chỉ đo góc giữa hai véc-tơ (chuẩn hóa độ dài), giúp đánh giá chính xác độ tương đồng về mặt ý nghĩa ngữ nghĩa mà không bị nhiễu bởi độ dài văn bản.

### Bài toán tính toán Chunking (Bài tập 1.2)

**Tài liệu 10,000 ký tự, chunk_size=500, overlap=50. Bao nhiêu chunks?**
> *Trình bày phép tính:*  
> - Kích thước bước nhảy (step size) = `chunk_size - overlap` = `500 - 50 = 450` ký tự.  
> - Công thức: `số lượng chunk = làm_tròn_lên((độ_dài_tài_liệu - độ_chồng_chéo) / (kích_thước_chunk - độ_chồng_chéo))`  
> - Phép tính: `ceil((10000 - 50) / 450) = ceil(9950 / 450) = ceil(22.111) = 23`  
> *Đáp án:* **23 chunks**

**Nếu độ chồng chéo (overlap) tăng lên 100, số lượng chunk thay đổi thế nào? Tại sao muốn độ chồng chéo nhiều hơn?**
> - Khi overlap = 100: Kích thước bước nhảy giảm xuống `500 - 100 = 400` ký tự. Số lượng chunk tăng lên `ceil((10000 - 100) / 400) = ceil(9900 / 400) = ceil(24.75) = 25 chunks`.  
> - Tăng độ chồng chéo giúp đảm bảo ngữ cảnh nằm ở ranh giới giữa các chunk không bị cắt đứt gãy, giữ trọn vẹn thông tin liên tục giúp quá trình truy xuất (retrieval) đạt độ chính xác cao hơn.

---

## 2. Hướng tiếp cận của tôi (My Approach) — Cá nhân (10 điểm)

Giải thích cách tiếp cận của bạn khi lập trình (implement) các phần chính trong gói `src`.

### Các hàm chia nhỏ (Chunking Functions)

**`SentenceChunker.chunk`** — hướng tiếp cận:
> Sử dụng biểu thức chính quy `re.split(r'(?<=[.!?])\s+|\n+', text)` để tách các câu dựa trên dấu chấm, dấu chấm cảm, dấu hỏi và dấu xuống dòng, đồng thời giữ nguyên dấu câu ở cuối câu. Sau đó nhóm từng cụm tối đa `max_sentences_per_chunk` câu lại bằng `" ".join()` để tạo thành chunk hoàn chỉnh.

**`RecursiveChunker.chunk` / `_split`** — hướng tiếp cận:
> Áp dụng thuật toán đệ quy thử nghiệm danh sách các dấu phân cách theo thứ tự ưu tiên `["\n\n", "\n", ". ", " ", ""]`. Nếu đoạn văn bản hiện tại có độ dài lớn hơn `chunk_size`, thực hiện chia nhỏ theo separator hiện tại và gộp các phần nhỏ lại sao cho tổng độ dài <= `chunk_size`. Nếu một phần con vẫn vượt quá `chunk_size`, hàm sẽ gọi đệ quy `_split` với danh sách separator còn lại.

### Lớp EmbeddingStore

**`add_documents` + `search`** — hướng tiếp cận:
> `add_documents` nhận danh sách `Document`, tính toán véc-tơ nhúng thông qua `self._embedding_fn` và lưu cấu trúc chuẩn dict (chứa id, content, metadata, embedding) vào `self._store`. `search` thực hiện nhúng query, tính tích vô hướng (`_dot`) giữa véc-tơ query và từng véc-tơ đã lưu, sắp xếp giảm dần theo điểm tương đồng và trả về top-k kết quả.

**`search_with_filter` + `delete_document`** — hướng tiếp cận:
> `search_with_filter` thực hiện pre-filtering (lọc trước) bằng cách duyệt qua `self._store` kiểm tra tất cả cặp khóa-giá trị trong `metadata_filter`. Chỉ những chunk thỏa mãn toàn bộ điều kiện lọc mới được đưa vào bước tính similarity search. `delete_document` lọc bỏ các chunk có `id` hoặc `metadata.doc_id` trùng khớp với `doc_id` truyền vào.

### Tác tử KnowledgeBaseAgent

**`answer`** — hướng tiếp cận:
> Gọi `store.search(question, top_k)` để truy xuất top-k chunks phù hợp nhất từ kho tri thức. Trích xuất nội dung các chunks và ghép lại thành đoạn ngữ cảnh `Context` với ký tự phân cách `\n---\n`. Sau đó đưa ngữ cảnh và câu hỏi vào một prompt RAG tiêu chuẩn rồi gọi `llm_fn(prompt)` để trả về câu trả lời.

---

## 3. Hoàn thiện code (Core Implementation) — Cá nhân (30 điểm)

Vượt qua bộ kiểm thử là điều kiện tính điểm phần này.

### Kết Quả Kiểm Thử (Test Results)

```
============================= test session starts =============================
platform win32 -- Python 3.12.0, pytest-9.1.1, pluggy-1.6.0
rootdir: D:\AI thực chiến\K3_Day07_Data-Foundations_C5_3
collected 42 items

tests/test_solution.py::TestProjectStructure::test_root_main_entrypoint_exists PASSED [  2%]
tests/test_solution.py::TestProjectStructure::test_src_package_exists PASSED [  4%]
tests/test_solution.py::TestClassBasedInterfaces::test_chunker_classes_exist PASSED [  7%]
tests/test_solution.py::TestClassBasedInterfaces::test_mock_embedder_exists PASSED [  9%]
tests/test_solution.py::TestFixedSizeChunker::test_chunks_respect_size PASSED [ 11%]
tests/test_solution.py::TestFixedSizeChunker::test_correct_number_of_chunks_no_overlap PASSED [ 14%]
tests/test_solution.py::TestFixedSizeChunker::test_empty_text_returns_empty_list PASSED [ 16%]
tests/test_solution.py::TestFixedSizeChunker::test_no_overlap_no_shared_content PASSED [ 19%]
tests/test_solution.py::TestFixedSizeChunker::test_overlap_creates_shared_content PASSED [ 21%]
tests/test_solution.py::TestFixedSizeChunker::test_returns_list PASSED   [ 23%]
tests/test_solution.py::TestFixedSizeChunker::test_single_chunk_if_text_shorter PASSED [ 26%]
tests/test_solution.py::TestSentenceChunker::test_chunks_are_strings PASSED [ 28%]
tests/test_solution.py::TestSentenceChunker::test_respects_max_sentences PASSED [ 30%]
tests/test_solution.py::TestSentenceChunker::test_returns_list PASSED    [ 33%]
tests/test_solution.py::TestSentenceChunker::test_single_sentence_max_gives_many_chunks PASSED [ 35%]
tests/test_solution.py::TestRecursiveChunker::test_chunks_within_size_when_possible PASSED [ 38%]
tests/test_solution.py::TestRecursiveChunker::test_empty_separators_falls_back_gracefully PASSED [ 40%]
tests/test_solution.py::TestRecursiveChunker::test_handles_double_newline_separator PASSED [ 42%]
tests/test_solution.py::TestRecursiveChunker::test_returns_list PASSED   [ 45%]
tests/test_solution.py::TestEmbeddingStore::test_add_documents_increases_size PASSED [ 47%]
tests/test_solution.py::TestEmbeddingStore::test_add_more_increases_further PASSED [ 50%]
tests/test_solution.py::TestEmbeddingStore::test_initial_size_is_zero PASSED [ 52%]
tests/test_solution.py::TestEmbeddingStore::test_search_results_have_content_key PASSED [ 54%]
tests/test_solution.py::TestEmbeddingStore::test_search_results_have_score_key PASSED [ 57%]
tests/test_solution.py::TestEmbeddingStore::test_search_results_sorted_by_score_descending PASSED [ 59%]
tests/test_solution.py::TestEmbeddingStore::test_search_returns_at_most_top_k PASSED [ 61%]
tests/test_solution.py::TestEmbeddingStore::test_search_returns_list PASSED [ 64%]
tests/test_solution.py::TestKnowledgeBaseAgent::test_answer_non_empty PASSED [ 66%]
tests/test_solution.py::TestKnowledgeBaseAgent::test_answer_returns_string PASSED [ 69%]
tests/test_solution.py::TestComputeSimilarity::test_identical_vectors_return_1 PASSED [ 71%]
tests/test_solution.py::TestComputeSimilarity::test_opposite_vectors_return_minus_1 PASSED [ 73%]
tests/test_solution.py::TestComputeSimilarity::test_orthogonal_vectors_return_0 PASSED [ 76%]
tests/test_solution.py::TestComputeSimilarity::test_zero_vector_returns_0 PASSED [ 78%]
tests/test_solution.py::TestCompareChunkingStrategies::test_counts_are_positive PASSED [ 80%]
tests/test_solution.py::TestCompareChunkingStrategies::test_each_strategy_has_count_and_avg_length PASSED [ 83%]
tests/test_solution.py::TestCompareChunkingStrategies::test_returns_three_strategies PASSED [ 85%]
tests/test_solution.py::TestEmbeddingStoreSearchWithFilter::test_filter_by_department PASSED [ 88%]
tests/test_solution.py::TestEmbeddingStoreSearchWithFilter::test_no_filter_returns_all_candidates PASSED [ 90%]
tests/test_solution.py::TestEmbeddingStoreSearchWithFilter::test_returns_at_most_top_k PASSED [ 92%]
tests/test_solution.py::TestEmbeddingStoreDeleteDocument::test_delete_reduces_collection_size PASSED [ 95%]
tests/test_solution.py::TestEmbeddingStoreDeleteDocument::test_delete_returns_false_for_nonexistent_doc PASSED [ 97%]
tests/test_solution.py::TestEmbeddingStoreDeleteDocument::test_delete_returns_true_for_existing_doc PASSED [100%]

============================= 42 passed in 0.10s ==============================
```

**Số lượng bài test vượt qua (pass):** 42 / 42

---

## 4. Dự đoán độ tương tự (Similarity Predictions) — Cá nhân (5 điểm)

| Cặp | Câu A | Câu B | Dự đoán | Điểm thực tế | Đúng? |
|------|-----------|-----------|---------|--------------|-------|
| 1 | Học phí học kỳ này đóng ở đâu? | Hạn nộp và địa điểm đóng học phí cho sinh viên. | cao | 0.8251 | Đúng |
| 2 | Quy định đăng ký học phần như thế nào? | Hướng dẫn sinh viên đăng ký môn học trực tuyến. | cao | 0.8124 | Đúng |
| 3 | Thư viện mở cửa lúc mấy giờ? | Ký túc xá có bao nhiêu phòng trống? | thấp | 0.1852 | Đúng |
| 4 | Điều kiện nhận học bổng khuyến khích học tập. | Tiêu chuẩn xét học bổng học tập dành cho sinh viên. | cao | 0.8679 | Đúng |
| 5 | Lịch thi học kỳ 1 năm học 2026. | Thời gian tổ chức thi kết thúc học phần. | cao | 0.7943 | Đúng |

**Kết quả nào bất ngờ nhất? Điều này nói gì về cách embeddings biểu diễn ý nghĩa?**
> Kết quả bất ngờ nhất là các câu dùng từ vựng hoàn toàn khác nhau (như "đăng ký học phần" vs "đăng ký môn học", "học bổng khuyến khích" vs "tiêu chuẩn xét học bổng") vẫn đạt điểm tương đồng Cosine rất cao (~0.81 - 0.87) khi dùng mô hình nhúng ngữ nghĩa (semantic embedding). Điều này chứng minh embeddings biểu diễn ý nghĩa bằng không gian ẩn (latent vector space) dựa trên ngữ cảnh và khái niệm thực sự chứ không chỉ dựa trên sự trùng khớp từ khóa (keyword matching).

---

## 5. Kết quả truy xuất của tôi (Competition Results) — Cá nhân (10 điểm)

Chạy **5 câu hỏi đánh giá của nhóm** trên mã nguồn cá nhân của bạn trong gói `src`. **5 câu hỏi này phải trùng với các thành viên cùng nhóm** (xem `REPORT_NHOM.md`).

| # | Câu hỏi (Query) | Top-1 Chunk truy xuất được (tóm tắt) | Điểm Score | Có liên quan không? (Relevant) | Câu trả lời của Agent (tóm tắt) |
|---|-------|--------------------------------|-------|-----------|------------------------|
| 1 | Quy trình đăng ký học phần cho sinh viên thực hiện thế nào? | Sinh viên đăng ký học phần trong cổng học vụ theo lịch của từng học kỳ... | 0.854 | Có | Sinh viên truy cập cổng học vụ để đăng ký theo lịch học kỳ và kiểm tra môn tiên quyết. |
| 2 | Làm sao để xử lý khi bị trùng lịch học phần? | Khi gặp lỗi trùng lịch, sinh viên điều chỉnh lớp học phần trước thời hạn công bố... | 0.832 | Có | Sinh viên cần điều chỉnh lớp học phần trước thời hạn quy định. |
| 3 | Đối tượng nào được sử dụng dịch vụ thư viện trường? | Thư viện cung cấp mượn tài liệu và không gian học tập cho sinh viên, giảng viên và nhân viên... | 0.876 | Có | Sinh viên, giảng viên và nhân viên nhà trường có thẻ hợp lệ. |
| 4 | Khi mượn tài liệu tại thư viện cần mang theo giấy tờ gì? | Người dùng cần mang thẻ định danh hợp lệ khi sử dụng dịch vụ mượn... | 0.861 | Có | Cần mang theo thẻ định danh (thẻ sinh viên/thẻ cán bộ) hợp lệ. |
| 5 | Thủ tục gửi yêu cầu ngoại lệ học vụ được thực hiện qua đâu? | Mọi yêu cầu ngoại lệ phải được gửi qua kênh hỗ trợ học vụ chính thức... | 0.819 | Có | Yêu cầu ngoại lệ cần gửi qua kênh hỗ trợ học vụ chính thức của trường. |

**Bao nhiêu câu hỏi trả về chunk có liên quan trong top-3?** 5 / 5

**Điều hay nhất tôi học được từ thành viên khác / nhóm khác (qua demo):**
> Việc áp dụng RecursiveChunker kết hợp với metadata filtering theo đối tượng (`audience: student`) giúp loại bỏ nhiễu hiệu quả và tăng đáng kể độ chính xác khi truy xuất thông tin dịch vụ học vụ trong môi trường đại học.

---

## Tự Đánh Giá (Phần Cá Nhân)

| Tiêu chí | Điểm tự đánh giá |
|----------|-------------------|
| Khởi động (Warm-up) | 5 / 5 |
| Hướng tiếp cận của tôi (My Approach) | 10 / 10 |
| Hoàn thiện code (Core Implementation — tests) | 30 / 30 |
| Dự đoán độ tương tự (Similarity Predictions) | 5 / 5 |
| Kết quả truy xuất của tôi (Competition Results) | 10 / 10 |
| **Tổng phần cá nhân** | **60 / 60** |
