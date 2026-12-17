# Hướng dẫn học và chuẩn bị phỏng vấn

Đây là prototype được hỗ trợ tạo bằng AI. Trước khi phỏng vấn, tự chạy, đọc code và sửa ít nhất một tính năng. Khi được hỏi về đóng góp cá nhân, nói rõ AI hỗ trợ dựng bản đầu, phần nào bạn đã tự kiểm chứng hoặc sửa đổi. Không mô tả như dự án đã triển khai cho doanh nghiệp thật.

## 5 buổi ưu tiên

1. **Python + ETL**: chạy generator và ETL. Mở `src/validation.py`, giải thích `Decimal`, khóa nghiệp vụ, dữ liệu lỗi, vì sao không âm thầm ghi đè. Thêm test cho hóa đơn có ngày đến hạn trước ngày lập.
2. **SQL + đối soát**: mở `sql/reconciliation.sql`, chạy truy vấn SQLite. Vẽ ví dụ 1 hóa đơn 100, hai khoản thu 60 và 40; giải thích group trước join, signed amount và union keys. Tự thêm câu SQL lọc bank_only và công nợ lớn nhất.
3. **Automation/API**: dùng Swagger gửi JSON và Excel; chạy lại hai lần, quan sát accepted/repeated/replayed. Cài n8n rồi import workflow, chỉnh host, test webhook và chụp ảnh kết quả. Thử IMAP nếu có tài khoản test.
4. **BI**: mở dashboard HTML, hiểu từng KPI. Dùng Power BI Desktop nhập CSV, tạo measures trong `dashboard/measures.dax`, lưu PBIX và kiểm tra số liệu. So sánh doanh thu dồn tích với dòng tiền thực tế.
5. **AI + demo**: chạy trích xuất PDF và retrieval. Thử sửa total trên text để thấy cờ lỗi, hỏi câu không có tài liệu để thấy abstention. Nếu có quyền và API key, thử optional LLM trên dữ liệu giả. Chuẩn bị video demo 2–3 phút.

## Câu hỏi trọng tâm

- Vì sao dùng SQLite? Vì prototype cục bộ dễ tái lập, không cần server. PostgreSQL là bước nâng cấp, chưa triển khai.
- Đối soát ngân hàng khác đối soát hóa đơn? Một bên so tiền thực tế với sổ ERP; bên kia xác định mức thanh toán so với giá trị chứng từ. Không đồng nghĩa nhau.
- Tại sao cộng các dòng ledger trước JOIN? Một giao dịch có thể có nhiều bút toán; tránh nhân dòng và tổng tiền sai.
- Tỷ lệ 94,59% có phải accuracy mô hình không? Không, đó là tỷ lệ giao dịch khớp trong dữ liệu giả. So sánh với nhãn generator là kiểm tra logic, không đo hiệu quả thực tế.
- Khi email gửi trùng? Hash batch chống replay, khóa chính chống trùng nghiệp vụ. Nếu cùng khóa nhưng số tiền khác thì đưa vào lỗi thay vì ghi đè.
- RAG khác tìm kiếm TF-IDF? Retrieval là bước tìm tài liệu. RAG có thêm LLM tạo câu trả lời dựa trên ngữ cảnh. Bản local hiện là retrieval, tùy chọn LLM chưa test.
- Có dùng AI để tự ghi sổ không? Không. Output chỉ là đề xuất, cần kiểm tra tổng và người có thẩm quyền duyệt.
- Doanh thu khác dòng tiền? Bản demo ghi nhận theo ngày chứng từ, cash theo ngày sao kê; không phải báo cáo tài chính đầy đủ.

## Gợi ý bullet CV sau khi tự chạy/kiểm chứng

**Accounting Automation & Financial Analytics | AI-assisted personal prototype**

- Xây dựng/thực hành pipeline ETL Python và SQLite trên 12.595 dòng dữ liệu mô phỏng, chuẩn hóa dữ liệu và phát hiện 33 dòng đầu vào lỗi/trùng.
- Triển khai/kiểm chứng truy vấn SQL đối soát sao kê với sổ ERP, phân loại 4.347 giao dịch hợp lệ và theo dõi thanh toán một phần, công nợ.
- Thực hành FastAPI và dashboard HTML theo dõi doanh thu, chi phí, dòng tiền; kiểm chứng bộ 21 test tự động.

Chọn động từ phù hợp với phần đã tự làm; không ghi Power BI, n8n, LLM như kỹ năng đã triển khai nếu mới có template. Có thể thêm sau khi test thật.
