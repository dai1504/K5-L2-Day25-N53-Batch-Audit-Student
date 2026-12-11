"""Merge four reviewed QC files and verify them against the original sample and final lots.

Example:
    python scripts/merge_qc.py --sample local/qc_draft.csv --data data \
      --p1 local/qc_P1.csv --p2 local/qc_P2.csv \
      --p3 local/qc_P3.csv --p4 local/qc_P4.csv --out ket-qua/qc.csv
"""

import argparse
from collections import Counter
import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from labkit.qc_contract import FIELDS, LOTS, MIN_QC_PER_LOT, MIN_QC_TOTAL, population, valid_reviews
from scripts.split_qc_html import read_sample, split


def read_rows(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not set(FIELDS) <= set(reader.fieldnames or ()):
            raise ValueError(f"{path}: thiếu cột QC")
        return [{field: row[field] for field in FIELDS} for row in reader]


def identity(row):
    return row["lot"], row["frame"], row["box_id"]


def merge(sample_path, sources, data_dir, fixed_dir=None):
    sample = read_sample(sample_path)
    expected_by_role = split(sample)
    combined = {}
    for role, path in sources.items():
        rows = read_rows(path)
        expected = {identity(row): row for row in expected_by_role[role]}
        if len(rows) != len(expected) or {identity(row) for row in rows} != set(expected):
            raise ValueError(f"{path}: thiếu, thừa hoặc trùng box so với phần {role}")
        for row in rows:
            original = expected[identity(row)]
            if row["reviewer"] != role:
                raise ValueError(f"{path}: reviewer phải là {role}")
            if (row["class"], row["lot_sha256"]) != (original["class"], original["lot_sha256"]):
                raise ValueError(f"{path}: class hoặc lot_sha256 khác mẫu gốc tại {identity(row)}")
            combined[identity(row)] = row
    files = {lot: (fixed_dir / f"{lot}_fixed.json" if fixed_dir and (fixed_dir / f"{lot}_fixed.json").is_file()
                   else data_dir / lot / "prelabel.json") for lot in LOTS}
    eligible = set(population(files))
    ordered = [combined[identity(row)] for row in sample]
    valid = valid_reviews(ordered, eligible)
    if len(valid) != len(sample):
        raise ValueError(f"Chỉ {len(valid)}/{len(sample)} dòng hợp lệ; kiểm code, level, ID và phiên bản lô")
    counts = Counter(row["lot"] for row in valid)
    if len(valid) < MIN_QC_TOTAL or any(counts[lot] < MIN_QC_PER_LOT for lot in LOTS):
        raise ValueError("Bản gộp chưa đủ 60 box hoặc 8 box mỗi lô")
    return valid


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--fixed", type=Path)
    for role in ("p1", "p2", "p3", "p4"):
        parser.add_argument(f"--{role}", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    try:
        if args.out.exists() and not args.force:
            raise ValueError(f"{args.out} đã có; thêm --force nếu muốn ghi đè")
        rows = merge(args.sample, {role.upper(): getattr(args, role.lower()) for role in ("P1", "P2", "P3", "P4")},
                     args.data, args.fixed)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, FIELDS)
            writer.writeheader()
            writer.writerows(rows)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    print(f"Đã gộp {len(rows)} box từ 4 người -> {args.out}")


if __name__ == "__main__":
    main()
