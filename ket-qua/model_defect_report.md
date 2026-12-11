# Báo cáo lỗi model · Nhóm N53

## 1. Tóm tắt

Mẫu QC 60 box ghi 42 box có lỗi: `lo1` 8/10, `lo2` 4/10, `lo3` 7/11, `lo4` 7/10, `lo5` 5/8, `lo6` 11/11. E6 mức nặng lặp tại `lo1` (8/10), `lo5` (5/8), `lo6` (9/11), với nhiều ghi chú về cây, bụi, hàng rào hoặc cọc được gán thành vật. `lo4` có E3 chính/nặng 6/10; cả lô có 0/135 Car nằm trọn trong Bảng 4.3. Chưa có file sửa lô hoặc nhật ký T4, nên các quyết định Rework trong `decision.md` áp cho pre-label hiện tại.

## 2. Lỗi theo class × khoảng cách × lô

Số dưới đây là **box không OK trong mẫu QC**, không phải tỷ lệ lỗi toàn lô. Khoảng cách là khoảng cách ngang từ tâm box đến cảm biến. Mỗi box chỉ có một mã QC chính.

| Lô | Class | <15 m | 15–30 m | 30–50 m | Mã xuất hiện |
| --- | --- | ---: | ---: | ---: | --- |
| lo1 | Car | 0 | 2 | 1 | E6 |
| lo1 | Cyclist | 0 | 2 | 3 | E6 |
| lo2 | Cyclist | 0 | 2 | 1 | E3, E6 |
| lo2 | Truck | 0 | 0 | 1 | E6 |
| lo3 | Car | 1 | 2 | 3 | E2, E3, E6 |
| lo3 | Cyclist | 0 | 0 | 1 | E6 |
| lo4 | Car | 1 | 1 | 5 | E2, E3 |
| lo5 | Car | 0 | 1 | 1 | E6 |
| lo5 | Cyclist | 0 | 2 | 0 | E6 |
| lo5 | Pedestrian | 1 | 0 | 0 | E6 |
| lo6 | Car | 2 | 3 | 2 | E2, E6 |
| lo6 | Cyclist | 0 | 3 | 1 | E6 |

Nguồn: `ket-qua/qc.csv`, tọa độ tâm box trong `data/lo<n>/prelabel.json`. Dữ liệu gốc chỉ dùng trên máy, không đưa vào fork public.

## 3. Nguyên nhân gốc cần xác minh

| Lô | Giả thuyết | Bằng chứng |
| --- | --- | --- |
| lo1, lo5, lo6 | model | Nhiều E6 mức nặng qua nhiều frame; ghi chú QC mô tả box trùng cây/bụi/hàng rào/cọc. Cần mở thêm box và kiểm trường hợp khuất trước khi quyết định cách sửa. |
| lo4 | model | E3 chính/nặng 6/10 trong mẫu; toàn lô 0/135 Car trong Bảng 4.3, kích thước trung vị 3,540×1,486×1,274 m. Cần đối chiếu vật thật để xác nhận phép sửa scale. |
| lo3 | chưa xác định là lỗi cả lô | Script gắn L-Z do so mốc VF, nhưng mặt đất cục bộ không ủng hộ; E6 3/11 chưa vượt ngưỡng >30%. |

## 4. So với Day 24

Project Day 24 của nhóm có `ket-qua/rework_review.md` và `ket-qua/gold_report.md` trên máy. Bản rà soát sau sửa Day 24 ghi các box ma đặt trên bụi cây ở `s01f30` và `s03f06`, cùng một box Bus trên dải cây bụi ở `s03f35`; đây là kiểu nhầm vật tương tự E6 trên cây/bụi/hàng rào trong QC Day 25. Day 24 còn có ca sửa nhãn thủ công quá tay gây E2/E3 và ca Car/Truck bị đồng thuận sai. Các ví dụ đó cho thấy lỗi có thể đến từ cả pre-label lẫn thao tác sửa; chưa thể chuyển tỷ lệ lỗi hoặc F1 lịch sử Day 24 sang sáu lô Day 25 vì khác frame, khác snapshot và không có Gold cùng phiên bản.

## 5. Giới hạn

`audit_log.csv` ghi 10 lượt mở CVAT do Codex thực hiện trên lo1/lo4/lo5/lo6; thuộc tính `pp_id` đã được đối chiếu với ảnh LiDAR/camera local. `fix_log.csv` chỉ có tiêu đề vì chưa có phép sửa lô được giữ lại. `batch_report_sau_sua.json` được chạy trên cùng bản pre-label vì không có file `_fixed.json`, nên không phải bằng chứng cải thiện. Phân bố theo khoảng cách ở trên chỉ phản ánh 60 box đã lấy mẫu. Mã E6 cần camera/LiDAR xác nhận vì ít điểm trong box cũng có thể do vật ở xa hoặc bị che.
