"""Prioritise overdue enquiries from one synthetic CRM snapshot."""

import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Queue:
    eligible: int = 0
    late: int = 0
    overdue: int = 0
    pending: int = 0


def analyse(stream, target):
    if target <= 0:
        raise ValueError("target must be positive")
    rows = csv.reader(stream, strict=True)
    if next(rows, None) != ["lead_id", "channel", "age_min", "reply_min"]:
        raise ValueError("expected the same header as leads.csv")

    seen = set()
    queues = defaultdict(Queue)
    for row in rows:
        try:
            key, channel, age, reply = (field.strip() for field in row)
            if not key or not channel or key in seen:
                raise ValueError("missing ID or channel, or duplicate ID")
            age = int(age)
            reply = int(reply) if reply else None
            if age < 0 or (reply is not None and not 0 <= reply <= age):
                raise ValueError("impossible timing")
        except ValueError as error:
            raise ValueError(f"line {rows.line_num} — {error}") from error

        seen.add(key)
        queue = queues[channel]
        # Compare cohorts with the same opportunity to miss the deadline.
        if age <= target:
            queue.pending += 1
            continue
        queue.eligible += 1
        if reply is None:
            queue.overdue += 1
        elif reply > target:
            queue.late += 1
    if not seen:
        raise ValueError("no leads")
    return queues


def report(queues):
    lines = []
    for channel, q in sorted(queues.items()):
        missed = q.overdue + q.late
        rate = f"{missed}/{q.eligible} ({missed / q.eligible:.0%})" if q.eligible else "n/a"
        lines.append(f"{channel} | missed {rate} | overdue {q.overdue} | "
                     f"replied late {q.late} | excluded {q.pending}")

    peak = max(q.overdue for q in queues.values())
    if peak:
        top = sorted(name for name, q in queues.items() if q.overdue == peak)
        suffix = " each" if len(top) > 1 else ""
        lines.append(f"Review unanswered leads first in {', '.join(top)} ({peak} overdue{suffix}).")
    elif any(q.late for q in queues.values()):
        lines.append("No overdue leads. Review handoffs for late replies.")
    else:
        lines.append("No overdue leads at this snapshot.")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--target", type=int, default=60, help="minutes (default 60)")
    args = parser.parse_args()
    try:
        with args.file.open(encoding="utf-8-sig", newline="") as stream:
            print(report(analyse(stream, args.target)))
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
