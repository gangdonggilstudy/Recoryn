"""Summarize evidence/<label>/record.json (+ observer.json) into evidence/summary.json."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import PureWindowsPath, Path

HERE = Path(__file__).resolve().parent.parent
EV = HERE / "evidence"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    runs = []
    for d in sorted(p for p in EV.iterdir() if p.is_dir()):
        r = json.loads((d / "record.json").read_text("utf-8"))
        g = r["guard"]
        parts = PureWindowsPath(g["recoryn_file"]).parts
        in_tree = parts[-6:] == ("work", r["label"], "tree", "src", "recoryn", "__init__.py")
        failed = [
            (k.split("[")[-1].rstrip("]") if "[" in k else k.split("::")[-1])
            for k, o in r["outcomes"].items()
            if o["state"] != "passed"
        ]
        entry = {
            "label": r["label"],
            "units": r["units"],
            "crlf": r["crlf"],
            "ci_warnings": "error::ResourceWarning" in r["command"],
            "observe": "rcy_recheck_observer" in r["command"],
            "cf_variant": r.get("cf_variant", {}).get("name"),
            "mutant": r.get("mutant", {}).get("id"),
            "mutant_span_on_base": r.get("mutant", {}).get("span_on_base"),
            "counts": r["counts"],
            "failed_rows": failed,
            "first_failure": {
                k.split("[")[-1].rstrip("]"): o["message"][:120]
                for k, o in r["outcomes"].items()
                if o["state"] != "passed"
            },
            "wall_s": r["wall_s"],
            "mem_gb": [
                round(r["memory_gate"]["free_ram_gb"], 1),
                round(r["memory_gate"]["commit_free_gb"], 1),
            ],
            "blob": [
                r["blob_check"]["files"],
                r["blob_check"]["exact"],
                r["blob_check"]["crlf_normalized"],
                len(r["blob_check"]["mismatch"]),
                len(r["blob_check"]["extra_on_disk"]),
            ],
            "candidate_sha256": r["candidate_sha256"],
            "guard": {
                "socket": len(g["socket"]),
                "process": len(g["process"]),
                "credential_backend_calls": len(g["credential_backend_calls"]),
                "vaults_built": g["vaults_built"],
                "recoryn_from_archive_tree": in_tree,
            },
            "repo_head": r["repo_head"],
            "repo_status_unchanged": r["repo_status_unchanged"],
            "record_sha256": hashlib.sha256((d / "record.json").read_bytes()).hexdigest(),
        }
        obs = d / "observer.json"
        if obs.exists():
            o = json.loads(obs.read_text("utf-8"))
            entry["observer"] = {
                "ai_bridge_from_archive_tree": PureWindowsPath(o["ai_bridge_file"]).parts[-7:-4]
                == ("work", r["label"], "tree"),
                "nodes": {
                    n.split("[")[-1].rstrip("]"): {
                        "main_tick": v["main_tick"],
                        "bridge_tick": v["bridge_tick"],
                        "live_tick": v["live_tick"],
                        "live_step": v["live_step"],
                        "exceptions": {
                            k: v[k]
                            for k in (
                                "main_tick_exc",
                                "bridge_tick_exc",
                                "selected_tick_exc",
                                "live_tick_exc",
                                "live_step_exc",
                            )
                            if v[k]
                        },
                        "live_hold_nonnull": v["live_hold_nonnull"],
                        "provisional_transcribe": sum(1 for t in v["transcribe"] if t["provisional"]),
                        "provisional_via_live_step_in_live_tick": sum(
                            1
                            for t in v["transcribe"]
                            if t["provisional"]
                            and t["chain"][0].startswith("_live_step@ai_bridge.py:")
                            and t["in_live_tick"]
                        ),
                        "blocked_events": [[b["op"], b["chain"][0], b["chain"][1]] for b in v["blocked_events"]],
                        "retry_live": v["retry_live"],
                        "status_has_confirmation_required": any(
                            s.startswith("MODEL_CONFIRMATION_REQUIRED")
                            for s in v["job_status_after_live_tick"]
                        ),
                        "status_has_g11b_hold_text": any(
                            "임시 전사 보류" in s for s in v["job_status_after_live_tick"]
                        ),
                    }
                    for n, v in o["nodes"].items()
                },
            }
        runs.append(entry)
    summary = {"base": "8a11ecf1c45e804c5082c29add30bee4d969d938", "runs": runs}
    out = EV / "summary.json"
    out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    for x in runs:
        print(
            x["label"],
            x["counts"],
            "fail",
            x["failed_rows"],
            "span",
            [(s["base_from"], s["base_to"]) for s in (x["mutant_span_on_base"] or [])],
            "guard",
            x["guard"],
            "same",
            x["repo_status_unchanged"],
        )
        if "observer" in x:
            print("  observer tree", x["observer"]["ai_bridge_from_archive_tree"])
            for n, v in x["observer"]["nodes"].items():
                print("  ", n, v)
    print("summary sha256", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
