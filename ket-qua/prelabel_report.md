# T1 · Đo công pre-label trên frame Day 24 · N53

## Nguồn và phạm vi

Đã **chạy lại model Day 14** với `best_config.json` của Nguyễn Đại trên frame Day 24 `s01f30` từ Data-VF local. Đầu ra thật nằm trong `local/t1_pp.json`, đã đổi sang `local/t1_pre.csv`: **11 box** gồm 7 Car và 4 Cyclist. Bản Day 24 v1 của cùng frame từ snapshot `r2_L1_K2.csv` có **5 box** (2 Bus, 2 Truck, 1 Cyclist). Bản rework sau của Day 24 có **4 box** (2 Bus, 2 Truck) và được lưu ở `local/t1_final.csv` để làm mốc so thử. Ba phép đo dùng `scripts/prelabel.py cost --frame s01f30`.

Frame `s01f30` được nhóm tự chọn vì được phép chọn tự do. Đã tạo task CVAT local `D25-N53-T1-s01f30` **#45**, job **#45**, nạp 11 box Day 14 rồi rà soát cả 11 box qua camera/BEV. Snapshot trước và sau thao tác được xuất từ chính job này vào `local/t1_cvat_pre.csv` và `local/t1_cvat_final.csv` (11→10 box). `local/t1_final.csv` vẫn là snapshot rework Day 24 dùng để đối chiếu; không gọi nó là kết quả job mới.

## Kết quả đo công

| So sánh | Giữ | Sửa | Xóa | Thêm | Công sửa | Vẽ mới bản đích | Tiết kiệm so vẽ mới |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pre-label Day 14 → bản rework Day 24 | 0 | 0 | 11 | 4 | **7,3** | 4 | **−82,5%** |
| Pre-label Day 14 → Day 24 v1 | 0 | 0 | 11 | 5 | **8,3** | 5 | **−66,0%** |
| Bản rework Day 24 → Day 24 v1 | 4 | 0 | 0 | 1 | **1,0** | 5 | **80,0%** |
| **CVAT T1 trước → CVAT T1 sau** | **6** | **0** | **5** | **4** | **5,5** | **10** | **45,0%** |
| CVAT T1 sau → bản rework Day 24 | 4 | 0 | 6 | 0 | 1,8 | 4 | 55,0% |

Trong frame được chọn, pre-label chạy lại **không tiết kiệm công** theo quy tắc ghép BEV-IoU ≥0,5: model xuất chủ yếu Car/Cyclist, còn v1 gồm Bus/Truck/Cyclist. Số âm là kết quả của phép đo, không nên thay bằng kết quả lịch sử Day 24 của một model hoặc snapshot khác. Bản rework xóa Cyclist ở `s01f30` vì rà soát sau cho thấy 23 điểm chiếu lên bụi cây và camera không xác nhận người đi xe; xem `rework_review.md` trong project Day 24.

`checks.py` của nhóm ở Day 24 đã chạy trên `local/t1_pre.csv` với Data-VF cùng frame, xuất `local/t1_checks.csv`: **8 cờ trên 7/11 box** (E2: 2 cờ, E7: 6 cờ). Đây là các điểm cần xem lại; cờ tự động không tự xác nhận box sai.

## Đối chiếu với phép đo lịch sử Day 24

Snapshot pre-label cũ `r0_L1.csv` của Day 24 (khác lần chạy model bên trên) so với v1 cùng frame: giữ 4, xóa 1, thêm 1, công **1,3/5**, tiết kiệm **74%**. Sự khác biệt lớn giữa 74% và −66% cho thấy phải gắn mọi kết luận công sửa với đúng phiên bản model, cấu hình và frame.

## Box có thể dùng để kiểm trực quan tiếp

| Frame/box | Nguồn | Nhận định có bằng chứng |
| --- | --- | --- |
| `s01f30 #3` Truck | Day 24 v1 | QC5 Day 24 ghi đạt hướng, đáy, kích thước và lớp. |
| `s01f30 #4` Truck | Day 24 v1 | QC5 Day 24 ghi đạt; bản rework giữ hình học. |
| `s01f30 #5` Cyclist | Day 24 v1 | QC5 ban đầu ghi đạt, rà soát sau thấy điểm thuộc bụi cây và xóa ở bản rework; ví dụ về nguy cơ đồng thuận sai. |

## Nhật ký rà soát T1 trên CVAT

Đối chiếu ảnh bảy camera và BEV của frame. Ảnh mỗi box nằm ở `local/t1_box_01.png` … `local/t1_box_11.png`; ảnh toàn frame ở `local/t1_render_all.png`. Đây là thao tác kỹ thuật do Codex thực hiện theo yêu cầu của nhóm, không gán cho thành viên hoặc Coach.

| Box pre-label | Quyết định | Căn cứ trực quan |
| --- | --- | --- |
| p1 Car | Xóa | Khung chiếu lên bụi/cây ở cam09, không thấy thân xe. |
| p2 Car | Giữ | Sedan trắng ở cam01/cam03, BEV phù hợp. |
| p3 Car | Giữ | Sedan xanh ở cam06/cam09, BEV phù hợp. |
| p4 Car | Giữ | Sedan trắng ở cam08/cam09, BEV phù hợp. |
| p5 Car | Giữ tạm | Xe ở xa; ảnh nhỏ nên cần kiểm lại nếu dùng làm Gold. |
| p6 Car | Giữ tạm | Đối tượng xa, nhận dạng trên camera chưa chắc chắn. |
| p7 Car | Giữ tạm | Xe xa trên đường, khung BEV hợp lý; cần kiểm lại nếu dùng làm Gold. |
| p8–p11 Cyclist | Xóa | Các khung chiếu lên cây/bụi ở cam05–cam09, không xác nhận người đi xe. |

Thêm **2 Bus và 2 Truck** từ hình học bản rework Day 24 đã có, vì model bỏ sót các vật đó. Kết quả job #45 sau sửa có 6 Car, 2 Bus, 2 Truck. Bốn hình học thêm có nguồn từ Day 24, không phải đo mới bằng tay trong CVAT; ba Car xa còn bất định. Do đó mức **45%** là công từ pre-label đến bản sửa hiện tại, không phải chất lượng so với Gold độc lập. Khi so với rework Day 24 chỉ trùng bốn Bus/Truck; sáu Car hiện tại trở thành box dư theo bộ đối chiếu ấy.
