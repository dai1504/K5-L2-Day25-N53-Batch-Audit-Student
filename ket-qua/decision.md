# Quyết định ban đầu cho 6 lô · N53

Seed QC: `random.seed("N53")` · 60 box · ít nhất 8 box/lô. Mẫu được rút từ pre-label gốc; hiện không có `lo<n>_fixed.json` trong `ket-qua/`. Bảng dưới áp cho phiên bản dữ liệu đã được QC trong `qc.csv`.

| Lô | Mẫu QC | Quyết định | Lỗi lặp cấp lô | Chính | Nặng | Nguyên nhân gốc | Bằng chứng chính |
| --- | ---: | --- | --- | ---: | ---: | --- | --- |
| lo1 | 10 | Rework | L-OTHER · box ma trên cây/bụi | 0 | 8 | model | E6 nặng 8/10, trải trên `s01f29`, `s01f59`, `s03f49`, `s05f39`; ví dụ `s01f29/p12`, `s05f39/p23`. Script cấp lô hiện chưa phát hiện nhóm box ma. |
| lo2 | 10 | Release | L-NONE | 0 | 2 | — | E6 nặng 2/10; 2 E3 nhẹ; 6 OK. Lỗi E6 ở `s04f12/p12` và `s05f28/p7` là ca riêng, chưa chứng minh lỗi cả lô. |
| lo3 | 11 | Release | L-NONE | 2 | 3 | — | E6 nặng 3/11, dưới ngưỡng lặp >30%; E2 chính 1, E3 chính 1. Quy tắc starter từng báo L-Z cho Pedestrian từ trung vị −1,73 m so mốc −1,46 m (`n=7`), nhưng mặt đất cục bộ cho độ lệch trung vị khoảng +0,005 m; bản script mới không gắn L-Z. |
| lo4 | 10 | Rework | L-SIZE · Car quá nhỏ | 5 | 2 | model | E3 chính/nặng 6/10 box QC; thống kê toàn lô: 0/135 Car nằm trọn trong Bảng 4.3, trung vị dài/rộng/cao 3,540/1,486/1,274 m. Cần sửa có kiểm chứng trước khi Release. |
| lo5 | 8 | Rework | L-OTHER · box ma trên cây/bụi | 0 | 5 | model | E6 nặng 5/8, ví dụ `s01f18/p7`, `s01f40/p29`, `s02f33/p1`, `s05f19/p10`; ghi chú QC đối chiếu LiDAR và camera cho thấy vật thực là cây/bụi/cọc. |
| lo6 | 11 | Rework | L-OTHER · box ma tại hàng rào/bụi | 2 | 9 | model | E6 nặng 9/11, ví dụ `s01f56/p28` và `s03f57/p15`; 2 E2 chính. Script còn báo L-Z trên Car/Cyclist, nhưng lỗi box ma chiếm ưu thế trong mẫu QC. |

Luật quyết định: lô đủ mẫu được gợi ý **Rework** khi một mã lỗi mức nặng/chính lặp trên **hơn 30%** số box QC; nếu không, gợi ý **Release**. Nhóm đối chiếu thêm cảnh báo batch, ghi chú camera/LiDAR và Bảng 4.3 trước khi ghi quyết định trên. Không chọn Rework chỉ vì có vài box lỗi lẻ. Các nguyên nhân gốc `model` là giả thuyết từ mẫu hiện có, cần xác minh khi thực hiện T4. Chưa có phép sửa lô được ghi nhận, nên `final_file` của sáu lô đều là chuỗi rỗng.

Các ca lỗi riêng ở lô Release cần ghi phiếu lỗi. Nếu bất kỳ lô nào được sửa sau lúc rút mẫu, phải rút mẫu QC mới, kiểm lại, rồi cập nhật cả `qc.csv`, bảng quyết định và `diagnosis.json`.
