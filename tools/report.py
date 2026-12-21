#!/usr/bin/env python3
"""Summarize fair-comparison JSONL attempts into a grouped JSON report.

Contract (one JSON object per line, written by the benchmark client):
  success: {"arm": str, "shape": str, "rep": int>=1, "ok": true, "clients": int>=1,
            "wall_s": >0, "streams": [{"prompt_tokens": int>=0, "completion_tokens": int>=0,
            "ttft_s": >=0, "visible_s": null|>=0, "decode_s": >=0, "offset_s": >=0}, ...],
            "e2e_tps": >0, "decode_sum_tps": >0, "cold_est_tps": >0}
  failure: {"arm": str, "shape": str, "rep": int>=1, "ok": false, "error": non-empty str}

Rules enforced here (measurement-harness-hygiene):
  - Duplicate (arm, shape, rep) across all inputs is refused, not merged.
  - Corrupted numeric values (non-numeric, bool, NaN, inf, wrong sign) are refused.
  - Success and failure are never mixed silently: failures stay listed per group.
  - A group with fewer than EXPECTED_REPS valid reps is "incomplete", never "confirmed".
  - Verdict numbers are medians; min/max are shown raw, never used as the verdict.
  - cold_est_tps is an aggregate prefill ESTIMATE (prompt tokens / first-token time of
    the last stream from burst start); it is labelled as such and never summed per-stream.

Exit codes: 0 = report emitted (groups may be flagged incomplete), 2 = refused input.
Stdlib only. Deterministic: sorted groups, sorted reps, no clock or randomness.
"""

import argparse
import json
import math
import statistics
import sys

EXPECTED_REPS = 3


class Refused(Exception):
    """Input is untrustworthy; no report is emitted."""


def _num(x, where, field, lo=None, hi=None, allow_none=False):
    """Return x as float if it is a finite real number in range, else refuse."""
    if allow_none and x is None:
        return None
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise Refused(f"{where}: field {field!r} is not a finite number: {x!r}")
    if lo is not None and x < lo:
        raise Refused(f"{where}: field {field!r} is {x}, below minimum {lo}")
    if hi is not None and x > hi:
        raise Refused(f"{where}: field {field!r} is {x}, above maximum {hi}")
    return float(x)


def _int(x, where, field, lo=None, allow_none=False):
    if allow_none and x is None:
        return None
    if isinstance(x, bool) or not isinstance(x, int):
        raise Refused(f"{where}: field {field!r} is not an integer: {x!r}")
    if lo is not None and x < lo:
        raise Refused(f"{where}: field {field!r} is {x}, below minimum {lo}")
    return x


def _str(x, where, field):
    if not isinstance(x, str) or not x.strip():
        raise Refused(f"{where}: field {field!r} is not a non-empty string: {x!r}")
    return x


def parse_stream(where, idx, s):
    if not isinstance(s, dict):
        raise Refused(f"{where}: streams[{idx}] is not an object: {s!r}")
    return {
        "prompt_tokens": _int(s.get("prompt_tokens"), where, f"streams[{idx}].prompt_tokens", lo=1),
        "completion_tokens": _int(s.get("completion_tokens"), where, f"streams[{idx}].completion_tokens", lo=1),
        "ttft_s": _num(s.get("ttft_s"), where, f"streams[{idx}].ttft_s", lo=0.0),
        "visible_s": _num(s.get("visible_s"), where, f"streams[{idx}].visible_s", lo=0.0, allow_none=True),
        "decode_s": _num(s.get("decode_s"), where, f"streams[{idx}].decode_s", lo=0.0),
        "offset_s": _num(s.get("offset_s"), where, f"streams[{idx}].offset_s", lo=0.0),
    }


def parse_record(obj, where):
    if not isinstance(obj, dict):
        raise Refused(f"{where}: record is not an object")
    arm = _str(obj.get("arm"), where, "arm")
    shape = _str(obj.get("shape"), where, "shape")
    rep = _int(obj.get("rep"), where, "rep", lo=1)
    ok = obj.get("ok")
    if not isinstance(ok, bool):
        raise Refused(f"{where}: field 'ok' is not a boolean: {ok!r}")
    rec = {"arm": arm, "shape": shape, "rep": rep, "ok": ok, "where": where}
    rec["config"] = (_str(obj.get("engine"), where, "engine"),
                     _str(obj.get("model"), where, "model"),
                     _int(obj.get("depth"), where, "depth", lo=1), obj.get("priority"))
    if not ok:
        rec["error"] = _str(obj.get("error"), where, "error")
        return rec
    rec["clients"] = _int(obj.get("clients"), where, "clients", lo=1)
    rec["wall_s"] = _num(obj.get("wall_s"), where, "wall_s", lo=0.0)
    streams = obj.get("streams")
    if not isinstance(streams, list) or not streams:
        raise Refused(f"{where}: 'streams' must be a non-empty array")
    rec["streams"] = [parse_stream(where, i, s) for i, s in enumerate(streams)]
    expected = {"decode1":1, "decode4":4, "decode8":8, "cold1":1, "cold8":8, "mix":7}
    if expected.get(shape) != len(streams) or rec["clients"] != len(streams):
        raise Refused(f"{where}: client count does not match {shape}")
    pinned = streams[:-1] if shape == "mix" else streams
    budget = 256 if shape.startswith("decode") else 32
    if any(s["completion_tokens"] != budget or s["decode_s"] <= 0 for s in pinned):
        raise Refused(f"{where}: invalid output budget or decode timing")
    if shape == "mix" and (streams[6].get("visible_s") is None or streams[6]["offset_s"] < 1):
        raise Refused(f"{where}: missing visible answer or early short request")
    rec["e2e_tps"] = _num(obj.get("e2e_tps"), where, "e2e_tps", lo=0.0)
    rec["decode_sum_tps"] = _num(obj.get("decode_sum_tps"), where, "decode_sum_tps", lo=0.0)
    rec["cold_est_tps"] = _num(obj.get("cold_est_tps"), where, "cold_est_tps", lo=0.0)
    return rec


def load_records(paths):
    records = []
    for path in paths:
        try:
            with open(path, "r", encoding="utf-8") as fh:
                for lineno, line in enumerate(fh, start=1):
                    line = line.strip()
                    if not line:
                        continue
                    where = f"{path}:{lineno}"
                    try:
                        obj = json.loads(line)
                    except json.JSONDecodeError as exc:
                        raise Refused(f"{where}: line is not valid JSON: {exc}") from exc
                    records.append(parse_record(obj, where))
        except OSError as exc:
            raise Refused(f"cannot read {path}: {exc}") from exc
    if not records:
        raise Refused("no records found in inputs")
    seen = {}
    dupes = []
    configs = {}
    for rec in records:
        if configs.setdefault(rec["arm"], rec["config"]) != rec["config"]:
            raise Refused(f"{rec['where']}: mixed configurations for {rec['arm']}")
        key = (rec["arm"], rec["shape"], rec["rep"])
        if key in seen:
            dupes.append(f"{key[0]}/{key[1]}/rep{key[2]} (also at {seen[key]})")
        else:
            seen[key] = rec["where"]
    if dupes:
        raise Refused("duplicate arm+shape+rep: " + "; ".join(sorted(dupes)))
    return records


def _spread(values):
    return {
        "median": statistics.median(values),
        "min": min(values),
        "max": max(values),
    }


def summarize_group(arm, shape, recs):
    successes = sorted((r for r in recs if r["ok"]), key=lambda r: r["rep"])
    failures = sorted(({"rep": r["rep"]} for r in recs if not r["ok"]),
                      key=lambda f: f["rep"])
    valid_count = len(successes)
    status = "confirmed" if valid_count >= EXPECTED_REPS else "incomplete"

    out = {
        "arm": arm,
        "shape": shape,
        "status": status,
        "expected_reps": EXPECTED_REPS,
        "valid_count": valid_count,
        "valid_reps": [r["rep"] for r in successes],
        "failures": failures,
    }

    if successes:
        input_tokens = [sum(s["prompt_tokens"] for s in r["streams"]) for r in successes]
        out["input_tokens_actual"] = _spread(input_tokens)

        # Worst ttft_s across callers within each burst, then median across bursts.
        per_burst = [
            {"rep": r["rep"], "worst_ttft_s": max(s["ttft_s"] for s in r["streams"])}
            for r in successes
        ]
        out["ttft_worst_per_burst_s"] = {
            "per_rep": per_burst,
            "median": statistics.median(b["worst_ttft_s"] for b in per_burst),
        }

        out["throughput"] = {
            "e2e_tps": _spread([r["e2e_tps"] for r in successes]),
            "decode_sum_tps": _spread([r["decode_sum_tps"] for r in successes]),
            **({"cold_est_tps_estimate": _spread([r["cold_est_tps"] for r in successes])}
               if shape.startswith("cold") else {}),
        }

        if shape == "mix":
            per_rep = []
            out["mix_7th_ttft_s"] = _spread([r["streams"][6]["ttft_s"] for r in successes])
            for r in successes:
                per_rep.append({"rep": r["rep"], "visible_s": r["streams"][6]["visible_s"]})
            visible = [e["visible_s"] for e in per_rep if e["visible_s"] is not None]
            out["mix_7th_stream_visible_s"] = {
                "per_rep": per_rep,
                "median": statistics.median(visible) if visible else None,
            }
    return out


def build_report(records):
    groups = {}
    for rec in records:
        groups.setdefault((rec["arm"], rec["shape"]), []).append(rec)
    summaries = [summarize_group(arm, shape, groups[(arm, shape)])
                 for arm, shape in sorted(groups)]
    warnings = []
    for shape in ("decode1", "decode4", "decode8", "cold1", "cold8", "mix"):
        for arm in sorted({r["arm"] for r in records}):
            if (arm, shape) not in groups:
                warnings.append(f"{arm}/{shape}: no attempts")
        counts = [g["input_tokens_actual"]["median"] for g in summaries
                  if g["shape"] == shape and g["valid_count"]]
        if counts and max(counts) > 1.05 * min(counts):
            warnings.append(f"{shape}: input tokens differ by more than 5% across arms")
    for g in summaries:
        if g["status"] == "incomplete":
            warnings.append(
                f"{g['arm']}/{g['shape']}: only {g['valid_count']} of "
                f"{EXPECTED_REPS} valid reps — NOT confirmed"
            )
        if g["failures"]:
            warnings.append(
                f"{g['arm']}/{g['shape']}: {len(g['failures'])} failed attempt(s) "
                f"excluded from medians (reps {[f['rep'] for f in g['failures']]})"
            )
    return {
        "engine_model_depth_priority": {r["arm"]: r["config"] for r in records},
        "expected_reps": EXPECTED_REPS,
        "records_total": len(records),
        "groups": summaries,
        "warnings": warnings,
        "notes": [
            "input_tokens_actual = sum of prompt_tokens over streams in one attempt",
            "ttft_worst_per_burst_s = max ttft_s across callers within one burst; median across bursts",
            "cold_est_tps is an aggregate prefill estimate, not a measured server rate",
            "Use TTFT for the mixed burst. Visible time also includes model-specific reasoning.",
            "status confirmed requires >= expected_reps valid reps; incomplete groups are not verdicts",
        ],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("inputs", nargs="+", help="contracted JSONL attempt files")
    args = parser.parse_args(argv)
    try:
        records = load_records(args.inputs)
        report = build_report(records)
    except Refused as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, sort_keys=False, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
