"""Create four self-contained QC pages from a seeded, unreviewed qc.csv sample.

Example:
    python scripts/split_qc_html.py --sample local/qc_draft.csv --out-dir local/qc-share
"""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from labkit.qc_contract import FIELDS, LOTS, MIN_QC_PER_LOT, MIN_QC_TOTAL


PEOPLE = {
    "P1": "Nguyễn Thanh Thản",
    "P2": "Phan Thanh Hào",
    "P3": "Đào Quang Tuấn",
    "P4": "Nguyễn Đại",
}
QUOTAS = {
    "lo1": {"P1": 7, "P3": 3},
    "lo2": {"P3": 10},
    "lo3": {"P2": 4, "P4": 7},
    "lo4": {"P3": 2, "P4": 8},
    "lo5": {"P1": 8},
    "lo6": {"P2": 11},
}


def read_sample(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not set(FIELDS) <= set(reader.fieldnames or ()):  # keep the QC contract
            raise ValueError(f"{path}: thiếu cột mẫu QC")
        rows = [{field: row[field] for field in FIELDS} for row in reader]
    keys = [(row["lot"], row["frame"], row["box_id"]) for row in rows]
    counts = Counter(row["lot"] for row in rows)
    if (len(rows) < MIN_QC_TOTAL or len(keys) != len(set(keys))
            or any(counts[lot] < MIN_QC_PER_LOT for lot in LOTS)
            or any(row["reviewer"] or row["code"] or row["level"] for row in rows)):
        raise ValueError("Mẫu cần ít nhất 60 box, ít nhất 8/lô, không trùng và chưa chấm")
    return rows


def split(rows):
    counts = Counter(row["lot"] for row in rows)
    if counts == {lot: sum(QUOTAS[lot].values()) for lot in LOTS}:
        assignments = {role: [] for role in PEOPLE}
        by_lot = {lot: [row for row in rows if row["lot"] == lot] for lot in LOTS}
        for lot in LOTS:
            start = 0
            for role, n in QUOTAS[lot].items():
                assignments[role].extend(by_lot[lot][start:start + n])
                start += n
        return assignments
    roles = tuple(PEOPLE)
    return {role: rows[index::len(roles)] for index, role in enumerate(roles)}


def generate(sample, template, out_dir, force=False):
    rows = read_sample(sample)
    html = template.read_text(encoding="utf-8")
    marker = "<script>\n(() => {"
    if html.count(marker) != 1:
        raise ValueError(f"{template}: không tìm thấy điểm nhúng mẫu QC")
    out_dir.mkdir(parents=True, exist_ok=True)
    targets = {role: out_dir / f"qc_{role}.html" for role in PEOPLE}
    existing = [str(path) for path in targets.values() if path.exists()]
    if existing and not force:
        raise ValueError("File đã tồn tại; thêm --force nếu muốn tạo lại: " + ", ".join(existing))
    assignments = split(rows)
    for role, assigned in assignments.items():
        payload = json.dumps({"role": role, "name": PEOPLE[role], "rows": assigned},
                             ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
        page = html.replace(marker, f"<script>window.QC_ASSIGNMENT={payload};</script>\n{marker}")
        targets[role].write_text(page, encoding="utf-8")
    return {role: (path, len(assignments[role])) for role, path in targets.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", type=Path, default=ROOT / "local/qc_draft.csv")
    parser.add_argument("--template", type=Path, default=ROOT / "docs/lab/qc-viewer.html")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "local/qc-share")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    try:
        result = generate(args.sample, args.template, args.out_dir, args.force)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    for role, (path, n) in result.items():
        lots = Counter(row["lot"] for row in split(read_sample(args.sample))[role])
        print(f"{role} · {PEOPLE[role]}: {n} box ({dict(sorted(lots.items()))}) -> {path}")


if __name__ == "__main__":
    main()
