# Báo cáo cá nhân · Nguyễn Thanh Thản · 2A202603202

**Mã vai:** P1
**Phần việc được phân công:** Điều phối kế hoạch và tổng hợp báo cáo nhóm

**Trạng thái:** Bản tổng hợp từ hồ sơ project để thành viên đọc, sửa và xác nhận. Tài liệu hiện không có chữ ký hoặc xác nhận trực tiếp của P1; không dùng nó để quy các lượt mở/sửa box T4 cho thành viên.

## Phần việc có bằng chứng trong project

File `local/qc-file/qc_P1.csv` có 15 dòng mang mã reviewer P1: lo1 7, lo5 8. Kết quả trong phần này: E6 10, OK 5. Bốn file được gộp thành `ket-qua/qc.csv` đủ 60 box hợp lệ, dấu vân tay khớp pre-label hiện tại. Báo cáo nhóm và `decision.md` dùng kết quả đó để đề xuất Rework lo1/lo4/lo5/lo6, Release lo2/lo3.

T1 đã có job CVAT #45 và snapshot trước/sau do Codex thao tác theo yêu cầu nhóm; chưa có nhật ký cá nhân để quy phần việc này cho thành viên. T4 đã có 10 lượt mở CVAT do Codex ghi trong `audit_log.csv`, nhưng chưa có phép sửa lô chính thức. Kế hoạch bổ sung trong `audit_plan.md` được lập sau QC, không phải mốc push ban đầu.

## Exit ticket

### 1. Lỗi cả lô khác lỗi một box thế nào?

Một box E6 riêng lẻ có thể do vật ở xa hoặc bị che. Ở lo1, **L-OTHER** là nghi vấn cấp lô vì QC có 8/10 E6 nặng trên bốn frame; phần P1 ghi 5 box E6 của lo1. Có thể kiểm `qc.csv` theo frame và đối chiếu camera/LiDAR để bác bỏ kết luận box ma.

### 2. Sau một phép sửa, bằng chứng nào để giữ hay hoàn tác?

Bản thử Day 25 trong `local/candidate_fix/` scale 135 Car của lo4 ×1,18 và giữ đáy. Tỷ lệ Car nằm trọn trong Bảng 4.3 tăng **0/135 → 88/135**; cờ E3 giảm **49 → 2**. Kiểm LiDAR/camera local ở `s03f52 p22` và `s04f07 p20` cho thấy p22 bị che khuất, còn khung p20 sau scale phủ rộng hơn thân xe và xuống vùng đường (ảnh đối chiếu lưu local, không đưa camera lên fork). Vì có phản ví dụ, **không giữ phép scale đồng loạt**: bản thử vẫn ở `local/`, chưa đưa vào `ket-qua/lo4_fixed.json`. Muốn sửa thật cần mở thêm box đại diện trong CVAT, ghi `fix_log.csv`, chỉnh theo nhóm đồng nhất và rút QC mới vì SHA thay đổi.

### 3. Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC?

Chọn **Hold**; xem cả 7 box, ghi số thiếu vào `diagnosis.json` qua trường `qc_shortfall`, và giải thích trong `decision.md`. Không bù box của lô khác để giả vờ lô này đã đủ 8.

## Cần xác nhận

Nguyễn Thanh Thản kiểm lại mô tả phần việc, kết quả QC và câu 2 của exit ticket; bổ sung ghi chép T1/T4 của mình nếu có trước khi đưa báo cáo cá nhân vào bản nộp.
