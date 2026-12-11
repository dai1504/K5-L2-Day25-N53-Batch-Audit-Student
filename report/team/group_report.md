# Báo cáo nhóm N53 · K5-L2 · Day 25: Kiểm định pre-label theo lô

## 1. Thành viên và phạm vi

| MSSV | Họ và tên | Mã vai | Phân công |
| --- | --- | --- | --- |
| 2A202603202 | Nguyễn Thanh Thản | P1 | Kế hoạch và tổng hợp báo cáo |
| 2A202603165 | Phan Thanh Hào | P2 | Script kiểm tra và sửa lô |
| 2A202603194 | Đào Quang Tuấn | P3 | Nhật ký kiểm định và phiếu lỗi |
| 2A202603072 | Nguyễn Đại | P4 | QC và quyết định |

Chi tiết phân công vòng đọc báo cáo, mở box và xác minh xem [TEAM.md](../../TEAM.md). Đây là phân công để triển khai; repo hiện chưa có nhật ký chứng minh phần việc thực tế của từng người.

Báo cáo này phân tích mã nguồn, tài liệu và dữ liệu sáu lô từ gói `d25-lots.enc`. Gói có **163.952.712 byte**, mã SHA-256 `1566764b5a7c3cf409ac8a1a247c8a82391bf5f65df5bf73e6e9715889bc2366`, đã mở thành công vào `data/` và vượt qua `check_setup.py --data data --counts`. Dữ liệu thô nằm trên máy, không đưa lên Git. Mẫu QC 60 box đã được gộp và kiểm hợp lệ. T1 đã chạy lại model Day 14, chọn frame Day 24 `s01f30` theo quyền chọn tự do, sửa job CVAT #45 và xuất snapshot trước/sau. T4 đã mở 10 box trực tiếp trên CVAT, ghi `audit_log.csv` và thử sửa trên bản sao; chưa có phép sửa lô được xác minh và QC mới. Quyết định T6 hiện áp cho pre-label gốc.

## 2. Mục tiêu, tiêu chí và phương pháp

Bài toán là phát hiện lỗi lặp trên nhiều box 3D của cùng class trong sáu lô pre-label, với ngân sách **40 lượt mở box**. Nhóm dùng thống kê cả lô để chọn box cần xem, sửa bằng phép biến đổi có phạm vi rõ, xác minh trên box khác và QC độc lập trước khi quyết định. QC cần ít nhất **60 box**, ít nhất **8 box mỗi lô** nếu đủ box trong bán kính ngang 50 m; lượt QC không tính vào 40 lượt soi ([README.md](../../README.md), [RULES.md](../../RULES.md)).

Mã lỗi cấp box là E1–E8; lỗi cấp lô gồm `L-YAW`, `L-SIZE`, `L-Z`, `L-XY`, `L-OTHER`, `L-NONE`. Vài box sai riêng lẻ không đủ chứng minh lỗi cả lô. Chẩn đoán cần số lượng mẫu, trung vị hoặc tỷ lệ theo class, đối chiếu với mặt đất, điểm LiDAR, kích thước tham chiếu và các lô khác; cảnh báo yaw Cyclist còn cần ảnh camera xác nhận ít nhất hai lần ([hướng dẫn T3](../../ngay-25/lab-25.md)).

Theo [RUBRIC.md](../../RUBRIC.md), công sửa = `0,3 × số box xóa + 1 × số box thêm + 0,5 × số box sửa`. T1 phải so pre-label, bản sửa và nhãn Day 24 v1 trên một frame khác sáu lô. Mức cải thiện một lô cần công gốc, công cuối và công tham chiếu; thiếu các đầu vào này thì không thể tính.

## 3. Kiến trúc project và luồng dữ liệu

| Thành phần | Vai trò đã xác nhận từ mã nguồn | Đầu ra |
| --- | --- | --- |
| [check_setup.py](../../check_setup.py), [labkit/vault.py](../../labkit/vault.py) | Kiểm môi trường và dữ liệu, mở gói mã hóa | `data/lo1` … `data/lo6` trên máy |
| [scripts/prelabel.py](../../scripts/prelabel.py) | Tạo/đẩy task CVAT, đổi JSON sang CSV, ghép box và tính công sửa | Task CVAT, kết quả T1 |
| [src/batch_checks.py](../../src/batch_checks.py) | Chạy quy tắc box/lô trong 50 m, xuất cảnh báo và thống kê class | `batch_report.json`, `flags.csv` |
| [scripts/fix_lot.py](../../scripts/fix_lot.py) | Đổi kích thước, dịch, xoay, xóa box theo class/ID | `lo<n>_fixed.json` |
| [scripts/audit_report.py](../../scripts/audit_report.py) | Tổng hợp nhật ký mở box | Số lượt đã dùng |
| [scripts/qc_sample.py](../../scripts/qc_sample.py), [labkit/qc_contract.py](../../labkit/qc_contract.py) | Rút mẫu bằng seed, kiểm dòng QC và dấu vân tay hình học | `qc.csv`, gợi ý phán quyết |
| [scripts/quality_3d.py](../../scripts/quality_3d.py) | So nhãn 3D, xuất job CVAT và tính sai lệch | Bảng đối chiếu T1/T4 |
| [labkit/__main__.py](../../labkit/__main__.py), [labkit/git_gate.py](../../labkit/git_gate.py) | Kiểm hồ sơ, mốc khóa và rò rỉ dữ liệu | Kết quả `plan` đến `submit` |

Luồng dự kiến: mở gói → tạo task CVAT → đo công T1 và khóa kế hoạch T2 → chạy kiểm tra T3 → mở box, sửa, đo lại T4 → lập phiếu lỗi T5 → QC và quyết định T6 → phản biện và nộp T7–T8. `lot_sha256` trong `qc.csv` gắn mẫu QC với hình học bản cuối để phát hiện việc dùng mẫu cũ sau khi sửa lại.

## 4. Hiện trạng triển khai và giới hạn kỹ thuật

`src/batch_checks.py` có ba quy tắc box: E2 khi đáy lệch mặt đất quá 0,3 m; E3 khi kích thước vượt biên tham chiếu đã nới 15%; E6 khi dưới 5 điểm LiDAR nằm trong box. E6 chỉ là dấu hiệu vì vật xa hoặc bị che cũng có thể ít điểm. Quy tắc cấp lô đã bổ sung L-SIZE nếu class có ≥20 box, dưới 20% nằm trong Bảng 4.3 và trung vị một cạnh vượt biên ≥5%; L-Z dùng trung vị độ lệch đáy với mặt đất cục bộ trên ≥12 box, ngưỡng 0,35 m. Quy tắc cũ so riêng với mốc VF 0,25 m đã từng báo nhầm `lo3`.

Theo [hướng dẫn T3](../../ngay-25/lab-25.md), `batch_report.json` đã lưu `class_metrics`: trung vị kích thước/độ lệch đáy, lệch tâm điểm trong box, tỷ lệ Cyclist ngược yaw so Car gần và tỷ lệ cờ E theo class. Script vẫn chưa tự kết luận L-XY, L-YAW hoặc box ma chứa nhiều điểm cây/bụi vì những tín hiệu này cần camera xác nhận. Việc script không báo các kiểu này **không chứng minh** chúng vắng mặt. QC và camera bổ sung bằng chứng cho quyết định T6.

`scripts/fix_lot.py` sửa theo thứ tự scale → dịch → yaw, có tùy chọn giữ đáy khi thay chiều cao. Mỗi phép sửa cần ghi tham số, phạm vi, số box, chỉ số trước/sau trong `fix_log.csv`, rồi xác minh trên ít nhất hai box khác. `qc_sample.py` rút mẫu bằng seed `N53`; phần tổng hợp gợi ý Hold nếu dưới 8 box, Rework nếu một mã lỗi mức `nang`/`chinh` lặp trên hơn 30% mẫu, Release trong các trường hợp còn lại. Quyết định cuối vẫn cần đối chiếu luật trong README và bằng chứng thực tế.

`.gitignore`, [RULES.md](../../RULES.md) và `labkit` ngăn đưa dữ liệu thô lên fork. `lock-d25` khóa T1–T6; sau đó chỉ được thêm PDF, báo cáo và bản đổi phán quyết theo [SUBMISSION.md](../../SUBMISSION.md). Tag `lock-d25` đã được push trên commit `e20dc4a` trước hạn khóa 17:25; `submit-d25` chờ hoàn tất phần sau khóa.

## 5. Số liệu sáu lô và chẩn đoán sơ bộ

Mỗi lô có **6 frame**. Tổng có **1.092 box** trong JSON gốc; trong bán kính ngang 50 m còn **1.060 box** (`lo1` 219, `lo2` 114, `lo3` 183, `lo4` 170, `lo5` 182, `lo6` 192). Lệnh `src/batch_checks.py` sinh [batch_report.json](../../ket-qua/batch_report.json) và [flags.csv](../../ket-qua/flags.csv) với 516 cờ box. Một box có thể mang nhiều cờ, nên 516 không phải số box lỗi riêng biệt.

| Lô | Tín hiệu định lượng ban đầu | Cảnh báo script hiện tại | Diễn giải sau QC | Kết quả T6 |
| --- | --- | --- | --- | --- |
| lo1 | Cyclist: đáy trung vị −1,183 m, lệch mốc VF +0,377 m (`n=69`); lệch mặt đất cục bộ trung vị +0,209 m (`n=67`) | `L-NONE` | QC thấy E6 nặng 8/10 trên nhiều frame; script chưa bắt box ma cấp lô | Rework, chưa sửa |
| lo2 | Car: tâm điểm LiDAR trong box lệch tâm box theo x trung vị −0,554 m (`n=57/61` box có ≥10 điểm), so với −0,070 m ở lo3 (`n=130/138`) | `L-NONE` | QC 6 OK, 2 E6 nặng, 2 E3 nhẹ; chưa đủ bằng chứng L-XY hoặc lỗi lặp toàn lô | Release, ghi lỗi lẻ |
| lo3 | Pedestrian: đáy lệch mốc VF −0,270 m (`n=7`), nhưng lệch mặt đất cục bộ trung vị chỉ +0,005 m (`n=7`) | `L-NONE` | QC E6 nặng 3/11, E2 chính 1/11, E3 chính 1/11; không mã nào vượt ngưỡng >30% | Release, tiếp tục kiểm lỗi lẻ |
| lo4 | Car: trung vị dài/rộng/cao 3,540/1,486/1,274 m; **0/135** box Car nằm trọn trong Bảng 4.3. Cyclist có đáy lệch mặt đất cục bộ +0,213 m (`n=30`) | `L-SIZE` | QC E3 chính/nặng 6/10, củng cố L-SIZE ở Car | Rework, chưa sửa |
| lo5 | Pedestrian: 2/10 box trong Bảng 4.3; đáy lệch mặt đất cục bộ trung vị +0,494 m (`n=10`), trong khi lệch mốc VF +0,127 m | `L-NONE` | QC E6 nặng 5/8, phần lớn trên cây/bụi/cọc theo ghi chú | Rework, chưa sửa |
| lo6 | Car/Cyclist: đáy lệch mặt đất cục bộ trung vị +0,518/+0,555 m (`n=117/56`); so mốc VF +0,510/+0,670 m | `L-Z` | QC E6 nặng 9/11 và E2 chính 2/11; box ma chiếm ưu thế trong mẫu | Rework, chưa sửa |

Các tỷ lệ kích thước dùng **Bảng 4.3 nguyên gốc**, còn E3 trong `flags.csv` dùng biên đã nới 15%, vì vậy hai con số không đồng nhất. Độ lệch tâm điểm chỉ dùng box có ít nhất 10 điểm bên trong; riêng cột lo2 là trung vị trên tập đó, không nên coi là vector dịch chính xác để áp dụng ngay.

Mẫu QC [qc.csv](../../ket-qua/qc.csv) gồm 60/60 dòng hợp lệ, phân bổ 10/10/11/10/8/11 box theo thứ tự lo1–lo6. [decision.md](../../ket-qua/decision.md) và [diagnosis.json](../../ket-qua/diagnosis.json) ghi quyết định ban đầu; bốn lô Rework có bằng chứng lỗi lặp, hai lô Release còn lỗi lẻ cần theo dõi. T4 đã mở 10 box trên CVAT: lo1/lo4/lo5 mỗi lô 2, lo6 4; còn 30 lượt trong ngân sách. Nhật ký ghi người mở là Codex, không quy cho thành viên. Nếu sửa lô, chạy lại báo cáo, xác minh ít nhất hai box khác rồi rút lại mẫu QC vì SHA hình học đã đổi.

## 6. Phép đo T1 và thử sửa T4 trên bản sao

Trên frame Day 24 `s01f30`, model Day 14 của nhóm tạo 11 box (7 Car, 4 Cyclist). Nhãn Day 24 v1 có 5 box; snapshot rework có 4 box. Theo quy tắc công của bài, pre-label mới → v1 tốn **8,3/5 công vẽ mới**, tức tiết kiệm **−66%**; pre-label mới → rework tốn **7,3/4**, tức **−82,5%**; rework → v1 tốn **1/5**, tức **80%**. `checks.py` Day 24 tạo 8 cờ trên 7/11 box (E2: 2; E7: 6). Sau khi nạp 11 box vào task CVAT T1 #45, đã xem camera/BEV, giữ 6, xóa 5 và thêm 4 box từ rework Day 24. Xuất job sau sửa có 10 box; công **5,5/10**, tiết kiệm **45%** so vẽ bản đó từ đầu. Ba Car xa vẫn cần xác minh nếu dùng làm Gold. [prelabel_report.md](../../ket-qua/prelabel_report.md) ghi nguồn và quyết định từng box.

Đã thử sửa bốn lô trên **bản sao chỉ lưu ở `local/candidate_fix/`**: xóa 8 box E6 nặng đã ghi ở lo1 và 5 box ở lo5; scale 135 Car lo4 ×1,18 với đáy giữ nguyên; xóa 9 box E6 nặng ở lo6 rồi hạ Car 0,52 m và Cyclist 0,56 m. Cờ box toàn bộ sáu lô giảm **516→390**; lo4 Car nằm trọn trong Bảng 4.3 tăng **0/135→88/135**, cờ E3 giảm **49→2**; lệch nền trung vị Car/Cyclist lo6 đổi **+0,518/+0,555 m → +0,002/−0,005 m**. Cảnh báo L-SIZE ở lo4 và L-Z ở lo6 biến mất theo quy tắc script. Đã mở đúng **10 box** trên CVAT, xác nhận `pp_id` và đối chiếu LiDAR/camera local: một số box ma ở lo1/lo5/lo6 được củng cố, đồng thời có **phản ví dụ**: `lo4/s04f07 p20` sau scale phủ rộng hơn thân xe; `lo6/s01f56 p40` và `s05f41 p14` hạ đáy nhưng vẫn lệch XY. Vì vậy chưa áp dụng phép sửa đồng loạt. Xóa box còn đổi `pN`, scale/dịch đổi SHA, nên không thể dùng 60 dòng QC hiện có để ra quyết định cho bản thử. Chưa có `lo<n>_fixed.json` trong `ket-qua/` và chưa coi bản thử là kết quả T4 chính thức.

## 7. Kiểm tra project tại thời điểm viết

| Kiểm tra | Kết quả | Diễn giải |
| --- | --- | --- |
| `check_setup.py --data data --counts` trong `.venv` | Đạt, đủ sáu lô và cấu trúc dữ liệu | Dữ liệu đã mở vào thư mục bị Git bỏ qua |
| `src/batch_checks.py data` trong `.venv` | Chạy thành công; xuất hai tệp bằng chứng | Cảnh báo `L-SIZE` ở lo4 và `L-Z` ở lo6; chưa bắt box ma lo1/lo5 |
| Gộp bốn CSV QC và kiểm T6 | Đạt 60/60 box, mỗi lô ≥8; dấu vân tay khớp pre-label hiện tại | Quyết định ban đầu: Rework lo1, lo4, lo5, lo6; Release lo2, lo3 |
| `.venv/bin/python -m pytest -q` | **58/58 test đạt** | Xác minh công cụ và thay đổi kiểm MSSV; không thay thế xem CVAT/QC |
| CVAT tại `http://localhost:8080` | Sáu task lo1–lo6 #40/#41/#42/#39/#43/#44 có lần lượt 220/145/183/170/182/192 cuboid; task T1 #45 có 10 box sau sửa | Tổng 1.092 cuboid đã nạp vào CVAT; 10 lượt mở T4 có trong `audit_log.csv`, chưa có sửa chính thức |
| Danh mục Git và hồ sơ nộp | `lock-d25` đã push; T1 đã xuất job CVAT, T2 là kế hoạch lập sau QC và push sau 15:00, T4 có 10 lượt mở và bản thử local nhưng 0 phép sửa chính thức | `submit-d25` tạo sau phần phản biện; mốc plan không đạt hạn 15:00 |
| Slide và báo cáo cá nhân | `present.pdf` đủ 5 trang; có 4 báo cáo theo MSSV | Slide nêu rõ chưa có phản biện; câu 2 dùng ví dụ Day 24 có số trước/sau, chưa thay được bằng chứng T4 Day 25; từng người cần xác nhận |

Bộ kiểm nộp bài ban đầu chỉ nhận MSSV toàn chữ số; đã sửa `labkit/git_gate.py` để nhận mã bắt đầu bằng chữ số và tiếp theo là chữ/số, khớp bốn MSSV nhóm cung cấp. Môi trường chạy dùng Python 3.12 trong `.venv`. Các test chủ yếu kiểm công cụ, hợp đồng QC, mốc Git và CVAT I/O; chúng không thay thế việc xác minh sáu lô thật.

## 8. Kết luận và phần cần hoàn tất sau thực nghiệm

Project đã có luồng làm việc, công cụ CVAT, sửa lô, rút mẫu QC và cổng tự soát. QC cho thấy box ma lặp ở `lo1`, `lo5`, `lo6` và kích thước Car sai có hệ thống ở `lo4`; `lo3` minh họa nguy cơ báo nhầm L-Z khi chỉ so mốc VF. Script đã thêm L-SIZE và mặt đất cục bộ cho L-Z, xuất thêm tín hiệu L-XY/L-YAW và tỷ lệ cờ nhưng chưa tự kết luận các lỗi cần camera xác nhận. T1 đã có job CVAT trước/sau và phép đo công thật; T4 có 10 lượt mở CVAT và phép thử trên bản sao nhưng **chưa có phép sửa lô hoặc QC sau sửa**. Quyết định T6 đã ghi cho bản pre-label hiện tại. Không có dữ liệu phản biện hoặc đáp án Coach nên chưa thể ghi “điều nhóm bỏ sót” như kết quả thực tế.

Để cải thiện điểm thực nghiệm, cần xác minh mốc push kế hoạch gốc, mở thêm box T4 theo ngân sách còn 30, kiểm tác động của mọi phép sửa được chọn trên camera/LiDAR, rồi rút và chấm lại QC cho lô đã sửa. [present.pdf](../../ket-qua/present.pdf) đã có 5 trang từ số liệu trên bản gốc nhưng chưa thể ghi kết quả Coach hoặc phản biện chưa diễn ra. Bốn báo cáo cá nhân đã có bản nháp, mỗi thành viên phải kiểm và bổ sung số sửa T4 của mình. Chỉ tạo `verdict_revised.json` nếu thực sự đổi phán quyết sau khóa. Danh mục tệp và mốc nộp đầy đủ nằm trong [SUBMISSION.md](../../SUBMISSION.md).
