"""Score a human-labeled clean/painted pair in physical pixels (S004)."""

import argparse
import json
from pathlib import Path


def coordinates(value, count):
    if not isinstance(value, list) or len(value) != count or any(type(i) is not int for i in value):
        raise ValueError(f"expected {count} integer physical-pixel coordinates")
    return value


def desktop_edges(frame):
    left, top, right, bottom = coordinates(frame["edges_in_crop"], 4)
    if min(left, top) < 0 or left >= right or top >= bottom:
        raise ValueError("invalid half-open crop rectangle")
    mx, my = coordinates(frame["monitor_origin"], 2)
    cx, cy = coordinates(frame["crop_offset_on_monitor"], 2)
    if min(cx, cy) < 0:
        raise ValueError("crop offset must be monitor-relative")
    return [left + mx + cx, top + my + cy, right + mx + cx, bottom + my + cy]


def placement(reference, painted):
    width = reference[2] - reference[0]
    height = reference[3] - reference[1]
    overlap = max(0, min(reference[2], painted[2]) - max(reference[0], painted[0])) * max(
        0, min(reference[3], painted[3]) - max(reference[1], painted[1])
    )
    area = width * height + (painted[2] - painted[0]) * (painted[3] - painted[1])
    iou = overlap / (area - overlap)
    tolerance = min(10, max(4, 0.05 * min(width, height)))
    errors = [abs(a - b) for a, b in zip(reference, painted)]
    return dict(iou=iou, edge_errors_px=errors, tolerance_px=tolerance,
                aligned=iou >= 0.80 and max(errors) <= tolerance)


def score(row):
    required = ("capture_consent", "reference_labeled_before_prediction", "stable_layout")
    if any(row.get(field) is not True for field in required):
        raise ValueError("unscorable pair: consent, blinding and stable layout must be confirmed")
    clean, paint = row["clean"], row["painted"]
    if not clean.get("frame_id") or not paint.get("frame_id") or clean["frame_id"] == paint["frame_id"]:
        raise ValueError("two distinct identified frames required")
    reference, observed = desktop_edges(clean), desktop_edges(paint)
    return dict(trial=row["trial"], attempt=row["attempt"], reference_desktop=reference,
                painted_desktop=observed, **placement(reference, observed))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("labels", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(score(json.loads(args.labels.read_text(encoding="utf-8-sig"))), indent=2))
    except (KeyError, TypeError, ValueError, OSError) as exc:
        parser.exit(2, f"Unscorable: {exc}\n")
