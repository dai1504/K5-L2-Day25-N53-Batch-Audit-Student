# Kế hoạch kiểm định bổ sung · Nhóm N53

**Trạng thái:** lập sau khi đã có QC để hướng dẫn T4 còn thiếu. Đây không phải bản kế hoạch đã push trước 15:00; thời điểm nộp gốc chỉ được xác minh từ GitHub/Coach. Không dùng tệp này để khẳng định nhóm đã mở hoặc sửa box trong T4.

## 1. Giả thuyết và cách bác bỏ

- **H1 · lo4 Car có L-SIZE:** QC E3 chính/nặng 6/10; toàn lô 0/135 Car trong Bảng 4.3. Bác bỏ phép scale đề xuất nếu 3 box đại diện sau sửa không ôm vật trên BEV/camera hoặc làm tỷ lệ đúng kích thước giảm.
- **H2 · lo6 có L-Z:** đáy Car/Cyclist lệch mặt đất cục bộ trung vị +0,518/+0,555 m trên 117/56 box. Bác bỏ nếu 3 box có mặt đất đáng tin cho lệch ≤0,30 m hoặc việc hạ box làm mất điểm vật.
- **H3 · lo1/lo5/lo6 có box ma lặp:** QC E6 nặng lần lượt 8/10, 5/8, 9/11. Bác bỏ nếu ít nhất 2 camera và LiDAR xác nhận vật thật tại 3 box độc lập mỗi lô.
- **H4 · cảnh báo L-Z cũ của lo3 là nhầm:** Pedestrian lệch mốc VF −0,270 m nhưng lệch mặt đất cục bộ trung vị +0,005 m (`n=7`). Bác bỏ nếu xem view bên/camera cho thấy đáy sai >0,30 m ở ít nhất 3 Pedestrian độc lập.

## 2. Thống kê cần dùng

| Chỉ số | Class | So với | Ngưỡng hành động |
| --- | --- | --- | --- |
| Trung vị dài/rộng/cao, tỷ lệ trong Bảng 4.3 | từng class, `n≥20` | Bảng 4.3 và lô khác | Tỷ lệ <20% và trung vị vượt biên ít nhất 5%: kiểm L-SIZE |
| Trung vị đáy trừ mặt đất cục bộ | từng class, ≥12 box có nền | `ctx.ground_z`, lô khác | Trị tuyệt đối trung vị >0,35 m: kiểm L-Z |
| E6 từ QC | từng class/lô | ảnh camera, LiDAR | Cùng mã chính/nặng >30% mẫu: kiểm lỗi lặp |
| Tâm box so tâm điểm trong box; yaw Cyclist so Car gần | từng class | camera/BEV | Chỉ dùng để chọn box, không sửa khi chưa xác nhận trực quan |

## 3. Ngân sách tối đa 40 lượt mở T4

T1 trên frame Day 24 không thuộc sáu lô, nên không trừ vào ngân sách này. Bảng là **phân bổ dự kiến**, không phải lượt đã dùng.

| Lô | Vòng 2: mở và xử lý | Vòng 3: xác minh box khác | Tổng dự kiến |
| --- | ---: | ---: | ---: |
| lo1 | 6 | 2 | 8 |
| lo2 | 3 | 1 | 4 |
| lo3 | 3 | 1 | 4 |
| lo4 | 6 | 2 | 8 |
| lo5 | 5 | 2 | 7 |
| lo6 | 7 | 2 | 9 |
| **Cộng** | **30** | **10** | **40** |

Chọn box từ nhiều frame, ưu tiên mã lỗi nặng/chính đã có trong `qc.csv`, sau đó thêm box ngẫu nhiên để kiểm phản ví dụ. Một lần mở box thật phải ghi `audit_log.csv` ngay với mã vai người mở.

## 4. Dừng và kết luận

- Nếu 3 box độc lập không xác nhận cùng lỗi, không sửa hàng loạt; ghi Hold khi bằng chứng vẫn mơ hồ.
- Nếu sửa thử làm chỉ số hoặc hình học xấu hơn, hoàn tác bản thử. Mỗi phép sửa cần tham số, số box, chỉ số trước/sau và ít nhất 2 box khác để xác minh.
- Sau bất kỳ thay đổi hình học nào, chạy lại báo cáo, rút QC mới bằng seed N53 và chấm lại mẫu vì `lot_sha256` cũ không còn hợp lệ.

## 5. Thay đổi sau kế hoạch gốc

Chưa có bản kế hoạch gốc hoặc giờ push để đối chiếu. Bản này được tạo sau QC để hướng dẫn công việc tiếp theo.

**Thay đổi 11/12/2026, sau QC:** đã mở 10 box trên các job CVAT #40/#39/#43/#44, gồm lo1: 2, lo4: 2, lo5: 2, lo6: 4; còn 30 lượt trong trần 40. Người mở là Codex theo yêu cầu nhóm, ghi đúng ở `audit_log.csv`. Các phép sửa hàng loạt thử trên bản sao có phản ví dụ trực quan, nên dừng trước khi thay nhãn gốc. Phân bổ 40 lượt ở trên vẫn là ngân sách dự kiến, không phải số đã sử dụng.
