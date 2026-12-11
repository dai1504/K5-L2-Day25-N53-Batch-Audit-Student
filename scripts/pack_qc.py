"""Build a private, self-contained QC ZIP for one member or all four members.

Only frames referenced by the embedded QC sample are copied. The ZIP is for offline
team distribution, not for the public submission fork (it contains LiDAR/cameras).
"""

import argparse
import csv
from io import StringIO
import json
from pathlib import Path
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from labkit.qc_contract import FIELDS


ROLES = ("P1", "P2", "P3", "P4")
ASSIGNMENT = re.compile(r"<script>window\.QC_ASSIGNMENT=(.*?);</script>")


def assignment(html_path):
    html = html_path.read_text(encoding="utf-8")
    match = ASSIGNMENT.search(html)
    if not match:
        raise ValueError(f"{html_path}: không có mẫu QC được gắn sẵn")
    payload = json.loads(match.group(1))
    if not payload.get("rows") or not set(FIELDS) <= set(payload["rows"][0]):
        raise ValueError(f"{html_path}: mẫu QC thiếu dữ liệu")
    return html, payload


def csv_bytes(rows):
    stream = StringIO(newline="")
    writer = csv.DictWriter(stream, FIELDS)
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8-sig")


def package_files(role, html_dir, data_dir, fixed_dir, full_lots=False):
    html_path = html_dir / f"qc_{role}.html"
    html, payload = assignment(html_path)
    if payload["role"] != role:
        raise ValueError(f"{html_path}: mã vai trong HTML không khớp")
    frames = {}
    for row in payload["rows"]:
        frames.setdefault(row["lot"], set()).add(row["frame"])
    files = []
    for lot, needed in sorted(frames.items()):
        lot_dir = data_dir / lot
        if full_lots:
            sources = sorted(path for path in lot_dir.rglob("*") if path.is_file())
            if not sources:
                raise ValueError(f"Thiếu thư mục {lot_dir}")
            files.extend((source, f"data/{lot}/{source.relative_to(lot_dir).as_posix()}") for source in sources)
        else:
            for source, target in (
                (lot_dir / "prelabel.json", f"data/{lot}/prelabel.json"),
                (lot_dir / "calib.json", f"data/{lot}/calib.json"),
            ):
                if not source.is_file():
                    raise ValueError(f"Thiếu {source}")
                files.append((source, target))
        fixed = fixed_dir / f"{lot}_fixed.json"
        if fixed.is_file():
            files.append((fixed, f"ket-qua/{fixed.name}"))
        for frame in sorted(needed):
            lidar = lot_dir / "lidar" / f"{frame}.bin"
            if not lidar.is_file():
                raise ValueError(f"Thiếu {lidar}")
            if not full_lots:
                files.append((lidar, f"data/{lot}/lidar/{frame}.bin"))
            cameras = sorted((lot_dir / "cameras" / frame).glob("*.jpg"))
            if not cameras:
                raise ValueError(f"Thiếu camera cho {lot}/{frame}")
            if not full_lots:
                files.extend((camera, f"data/{lot}/cameras/{frame}/{camera.name}") for camera in cameras)
    note = (
        f"QC Day 25 · N53 · {role} · {payload['name']}\n\n"
        f"1. Mở qc_{role}.html trong Chrome.\n"
        "2. Ở ô 02, chọn thư mục data trong thư mục cá nhân này.\n"
        "3. Chấm tất cả box, chọn mã lỗi và mức lỗi nếu cần.\n"
        f"4. Bấm Xuất CSV để lấy qc_{role}.csv; gửi CSV này cho người gộp.\n"
        "5. Nếu lô đã sửa sau khi rút mẫu, phải rút và chia mẫu QC mới.\n\n"
        + ("ZIP này chứa đầy đủ thư mục lo được giao, gồm LiDAR, camera, calib và cvat.zip.\n"
         if full_lots else "ZIP này chứa các frame cần QC.\n")
        + "Không tải ZIP hoặc data/ lên fork public.\n"
    )
    return html.encode("utf-8"), csv_bytes(payload["rows"]), note.encode("utf-8"), files, payload


def build(roles, out, html_dir, data_dir, fixed_dir, force=False, full_lots=False):
    if out.exists() and not force:
        raise ValueError(f"{out} đã có; thêm --force để tạo lại")
    packages = {role: package_files(role, html_dir, data_dir, fixed_dir, full_lots) for role in roles}
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for role, (html, sample, note, files, _) in packages.items():
            prefix = f"N53_QC_{role}/"
            archive.writestr(prefix + f"qc_{role}.html", html)
            archive.writestr(prefix + f"sample_{role}.csv", sample)
            archive.writestr(prefix + "HUONG_DAN.txt", note)
            for source, target in files:
                archive.write(source, prefix + target)
    return {role: (len(packages[role][4]["rows"]), len(packages[role][3])) for role in roles}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--role", choices=ROLES)
    choice.add_argument("--all", action="store_true")
    parser.add_argument("--html-dir", type=Path, default=ROOT / "local/qc-share")
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--fixed", type=Path, default=ROOT / "ket-qua")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--full-lots", action="store_true", help="đóng gói toàn bộ thư mục lo được giao")
    args = parser.parse_args()
    try:
        counts = build(ROLES if args.all else (args.role,), args.out, args.html_dir,
                       args.data, args.fixed, args.force, args.full_lots)
    except (OSError, ValueError, json.JSONDecodeError, zipfile.BadZipFile) as exc:
        parser.exit(2, f"{exc}\n")
    print(f"Đã tạo {args.out} ({out_size(args.out):.1f} MB): " +
          ", ".join(f"{role} {n} box, {files} file dữ liệu" for role, (n, files) in counts.items()))


def out_size(path):
    return path.stat().st_size / 1_000_000


if __name__ == "__main__":
    main()
