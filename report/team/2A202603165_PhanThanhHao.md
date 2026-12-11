# Báo cáo cá nhân · Phan Thanh Hào · 2A202603165

**Mã vai:** P2
**Phần việc được phân công:** Script kiểm tra và công cụ sửa lô

**Trạng thái:** Bản tổng hợp từ hồ sơ project để thành viên đọc, sửa và xác nhận. Tài liệu hiện không có chữ ký hoặc xác nhận trực tiếp của P2; không dùng nó để quy các lượt mở/sửa box T4 cho thành viên.

## Phần việc có bằng chứng trong project

File `local/qc-file/qc_P2.csv` có 15 dòng mang mã reviewer P2: lo3 4, lo6 11. Kết quả trong phần này: E2 2, E6 12, OK 1. Bốn file được gộp thành `ket-qua/qc.csv` đủ 60 box hợp lệ, dấu vân tay khớp pre-label hiện tại. Báo cáo nhóm và `decision.md` dùng kết quả đó để đề xuất Rework lo1/lo4/lo5/lo6, Release lo2/lo3.

T1 đã có job CVAT #45 và snapshot trước/sau do Codex thao tác theo yêu cầu nhóm; chưa có nhật ký cá nhân để quy phần việc này cho thành viên. T4 đã có 10 lượt mở CVAT do Codex ghi trong `audit_log.csv`, nhưng chưa có phép sửa lô chính thức. Kế hoạch bổ sung trong `audit_plan.md` được lập sau QC, không phải mốc push ban đầu.

## Exit ticket

### 1. Lỗi cả lô khác lỗi một box thế nào?

Lỗi một box E2 chưa đủ cho L-Z. Ở lo6, QC có 9/11 E6 nặng trên nhiều frame, gợi ý **L-OTHER**; cùng lúc script đo đáy Car/Cyclist lệch mặt đất cục bộ trung vị +0,518/+0,555 m, gợi ý L-Z. Cần tách box ma khỏi box có vật thật trước khi quyết định phép sửa độ cao.

### 2. Sau một phép sửa, bằng chứng nào để giữ hay hoàn tác?

Bản thử Day 25 trong `local/candidate_fix/` scale 135 Car của lo4 ×1,18 và giữ đáy. Tỷ lệ Car nằm trọn trong Bảng 4.3 tăng **0/135 → 88/135**; cờ E3 giảm **49 → 2**. Kiểm LiDAR/camera local ở `s03f52 p22` và `s04f07 p20` cho thấy p22 bị che khuất, còn khung p20 sau scale phủ rộng hơn thân xe và xuống vùng đường (ảnh đối chiếu lưu local, không đưa camera lên fork). Vì có phản ví dụ, **không giữ phép scale đồng loạt**: bản thử vẫn ở `local/`, chưa đưa vào `ket-qua/lo4_fixed.json`. Muốn sửa thật cần mở thêm box đại diện trong CVAT, ghi `fix_log.csv`, chỉnh theo nhóm đồng nhất và rút QC mới vì SHA thay đổi.

### 3. Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC?

Chọn **Hold**; xem cả 7 box, ghi số thiếu vào `diagnosis.json` qua trường `qc_shortfall`, và giải thích trong `decision.md`. Không bù box của lô khác để giả vờ lô này đã đủ 8.

## Cần xác nhận

Phan Thanh Hào kiểm lại mô tả phần việc, kết quả QC và câu 2 của exit ticket; bổ sung ghi chép T1/T4 của mình nếu có trước khi đưa báo cáo cá nhân vào bản nộp.
