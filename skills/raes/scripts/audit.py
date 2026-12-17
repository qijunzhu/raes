#!/usr/bin/env python3
"""Offline helpers for an external audit. Run scope or compare with --help."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from decimal import Decimal
from pathlib import Path


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def number(token: str) -> float:
    value = float(token)
    if not math.isfinite(value) or Decimal(token) != Decimal(str(value)):
        raise ValueError("Use finite numbers or normalized text for high-precision values")
    return value


def read(path: Path, expected: str | None = None):
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if expected is not None and digest != expected.lower():
        raise ValueError("Reconstruction differs from the locked SHA-256")
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique,
                      parse_float=number, parse_constant=number), digest


def text(value) -> bool:
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


def scope(path: Path, only: list[str] | None) -> dict:
    """Summarize the coordinator's verified inventory without opening its sources."""
    data, digest = read(path)
    if not isinstance(data, dict) or set(data) != {"checks", "materials"}:
        raise ValueError("Supply checks and materials in the inventory and names via --only")
    checks, materials = data["checks"], data["materials"]
    if not isinstance(checks, dict) or not checks or not isinstance(materials, dict):
        raise ValueError("Provide named checks and their material roles")
    names = list(checks) if only is None else only
    if not names or len(set(names)) != len(names):
        raise ValueError("Specify each selected check once")
    result = {}
    for name in names:
        roles = checks.get(name)
        if not text(name) or not isinstance(roles, list) or not roles or not all(map(text, roles)):
            raise ValueError(f"Unknown check or missing required material roles: {name}")
        if len(set(roles)) != len(roles):
            raise ValueError(f"Repeated material role for {name}")
        evidence = {}
        for role in roles:
            item = materials.get(role)
            if (not isinstance(item, dict) or set(item) != {"state", "evidence"}
                    or item["state"] not in ("available", "partial", "missing", "unchecked")
                    or not text(item["evidence"])):
                raise ValueError(f"Give the state and evidence for {role} in {name}")
            evidence[role] = item
        states = {item["state"] for item in evidence.values()}
        coverage = "full"
        if "missing" in states:
            coverage = "unavailable"
        elif "unchecked" in states:
            coverage = "unchecked"
        elif "partial" in states:
            coverage = "partial"
        result[name] = {"coverage": coverage, "materials": evidence}
    return {"inventory_sha256": digest, "selected": only or [], "checks": result}


def index(rows):
    if not isinstance(rows, list):
        raise ValueError("Comparison inputs must be JSON arrays")
    result = {}
    for i, row in enumerate(rows, 1):
        required = ("unit", "field", "source")
        if not isinstance(row, dict) or not all(text(row.get(key)) for key in required):
            raise ValueError(f"Missing unit, field or source on row {i}")
        other = set(row).difference(required)
        if other == {"gap"} and text(row["gap"]):
            pass
        elif other == {"value"} and (text(row["value"]) or isinstance(row["value"], (bool, int, float))):
            pass
        else:
            raise ValueError(f"Give one scalar value or an explicit gap on row {i}")
        key = (row["unit"], row["field"])
        if key in result:
            raise ValueError(f"Repeated unit and field: {key}. Resolve identity before comparison.")
        result[key] = row
    return result


def compare(reconstruction: Path, published: Path, locked: str) -> dict:
    """Compare pre-aligned inputs. The lock is checked before opening the comparator."""
    rows, original_hash = read(reconstruction, locked)
    left = index(rows)
    rows, published_hash = read(published)
    right = index(rows)
    if not left and not right:
        raise ValueError("Both comparison inputs are empty")
    counts = dict.fromkeys(("match", "different", "only_reconstructed", "only_published", "unresolved"), 0)
    pairs = []
    for key in sorted(left.keys() | right.keys()):
        a, b = left.get(key), right.get(key)
        if "gap" in (a or {}) or "gap" in (b or {}):
            status = "unresolved"
        elif a is None:
            status = "only_published"
        elif b is None:
            status = "only_reconstructed"
        else:
            x, y = a["value"], b["value"]
            if type(x) in (int, float) and type(y) in (int, float):
                # number() has verified that str(float) recovers the original decimal value.
                same = Decimal(str(x)) == Decimal(str(y))
            else:
                same = type(x) is type(y) and x == y
            status = "match" if same else "different"
        counts[status] += 1
        pairs.append({"status": status, "reconstructed": a, "published": b})
    return {"reconstruction_sha256": original_hash, "published_sha256": published_hash,
            "counts": counts, "pairs": pairs}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    plan = commands.add_parser("scope", help="Assess declared coverage without selecting work", allow_abbrev=False)
    plan.add_argument("inventory", type=Path)
    plan.add_argument("--only", nargs="+", help="Include only checks chosen by the researcher")
    check = commands.add_parser("compare", help="Align two snapshots by unit and field", allow_abbrev=False)
    check.add_argument("reconstruction", type=Path)
    check.add_argument("published", type=Path)
    check.add_argument("--locked-sha256", required=True, help="Recorded digest of the reconstruction")
    for sub in (plan, check):
        sub.add_argument("--output", type=Path, help="New JSON file (default stdout)")
    args = parser.parse_args(argv)
    try:
        if args.command == "scope":
            result = scope(args.inventory, args.only)
        else:
            result = compare(args.reconstruction, args.published, args.locked_sha256)
        report = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        if args.output is None:
            sys.stdout.buffer.write(report.encode("utf-8"))
        else:
            with args.output.open("x", encoding="utf-8", newline="\n") as handle:
                handle.write(report)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
