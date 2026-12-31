#!/usr/bin/env python3
"""Refresh docs/benchmark.md and the GA4GH summary table in README.md from JSON artefacts."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


def _hap_withdrawn(bench: dict) -> bool:
    """True when hap.py numbers must not be cited (forced alleles or pre-honesty JSON)."""
    if bench.get("claim_withdrawn"):
        return True
    alleles = bench.get("caller_uses_truth_alleles")
    return alleles is not False


def _hap_cell(bench: dict, key: str) -> str:
    if _hap_withdrawn(bench):
        return "*withdrawn — do not cite (forced alleles or pre-honesty artefact)*"
    val = bench.get(key)
    return "n/a" if val is None else str(val)


def _readme_happy_summary(bench: dict, root: Path) -> str:
    """README first screen. The synthetic data hold two variants a caller can find, so 0 is a finding."""
    if _hap_withdrawn(bench):
        return "withdrawn — do not cite (see docs/CLAIMS.md)"
    synthetic = (root / "data" / "synthetic_manifest.txt").is_file()
    f1 = bench.get("f1_score")
    if synthetic and f1 in (0, 0.0):
        return (
            "ran (blind caller) and found none of the variants that are in the test data (F1 0). "
            "Look into it before citing this run. Numbers: docs/benchmark.md"
        )
    f1_s = "n/a" if f1 is None else str(f1)
    return f"this slice only, not a GIAB paper (F1 {f1_s}). See docs/benchmark.md"


def _load_json(path: Path) -> dict | None:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def generate_africa_section(root: Path) -> str:
    """Africa resilience feature table for docs/benchmark.md."""
    africa = _load_json(root / "results" / "africa_results.json") or {}
    features = africa.get("detected_features") or {}

    def _status(key: str) -> str:
        return "detected (probe only — see africa_results.json)" if features.get(key) else "not detected"

    rows = [
        ("Offline Mode (SQLite)", "offline_mode"),
        ("ONT/Nanopore Ingestion", "ont_ingestion"),
        ("Multi-Pathogen Beacon", "multi_pathogen_beacon"),
        ("Outbreak Mode", "outbreak_mode"),
        ("Data Residency Audit", "residency_audit"),
        ("Reference Registry", "reference_registry"),
    ]

    lines = [
        "\n## Africa Resilience Features\n\n",
        "<!-- AFRICA_FEATURES_START -->\n",
        "| Feature | Status |\n",
        "|---------|--------|\n",
    ]
    for label, key in rows:
        lines.append(f"| {label} | {_status(key)} |\n")
    lines.append("<!-- AFRICA_FEATURES_END -->\n\n")
    lines.append(
        "*Probes are not a pass. `results/africa_results.json` `summary.verdict` is the contract "
        "(`passed` / `failed` / `not_evaluated`). Skip-only is not a pass.*\n"
    )
    return "".join(lines)


def _publication_block(
    root: Path,
    metrics: dict,
    dm: dict,
    dataset_line: str,
) -> str:
    """Cromwell vs Nextflow table, dataset sizes, DRS n for reviewers."""
    lines: list[str] = ["\n## Reviewer summary (pipeline smoke)\n\n"]

    # DRS micro: explicit n
    repeat_n = dm.get("repeat_n")
    if repeat_n is None:
        repeat_n = (dm.get("plain") or {}).get("samples")
        repeat_n = len(repeat_n) if isinstance(repeat_n, list) else "n/a"
    max_b = dm.get("max_bytes", "n/a")
    if isinstance(max_b, int) and max_b >= 1024 * 1024:
        max_b_disp = f"{max_b / (1024 * 1024):.1f} MiB (~{max_b:,} bytes)"
    elif isinstance(max_b, int):
        max_b_disp = f"{max_b:,} bytes"
    else:
        max_b_disp = str(max_b)
    has_at_rest = isinstance(dm.get("crypt4gh_at_rest"), dict) and not (
        dm.get("crypt4gh_at_rest") or {}
    ).get("skipped")
    drs_modes = (
        "plaintext storage vs **Crypt4GH-at-rest** (server decrypt on `/stream`, `--encrypted-object-id`)"
        if has_at_rest
        else "plaintext storage"
    )
    lines.append(
        f"**DRS `/stream` micro-benchmark:** median wall time uses **n = {repeat_n}** repeated "
        f"requests per mode ({drs_modes}; capped at **{max_b_disp}** per request unless `--max-bytes 0`). "
        f"See `scripts/drs_micro_benchmark.py` (`--repeat`, `--encrypted-object-id`).\n\n"
    )

    # Structured DRS micro summary for reviewers (keys in results/drs_micro.json)
    def _med(d: dict, path: str) -> str:
        cur = d
        for k in path.split("."):
            if not isinstance(cur, dict):
                return "n/a"
            cur = cur.get(k) or {}
        if isinstance(cur, dict) and cur.get("median") is not None:
            return str(cur["median"])
        return "n/a"

    plain_m = _med(dm, "plain.wall_seconds")
    ar_m = _med(dm, "crypt4gh_at_rest.wall_seconds")
    hdr_m = _med(dm, "crypt4gh.wall_seconds")
    enc_oid = dm.get("encrypted_object_id")
    lines.append("**DRS micro JSON keys** (`results/drs_micro.json`):\n\n")
    lines.append(
        "| JSON key | What is measured |\n"
        "|----------|------------------|\n"
        "| `plain` | `ref_fasta` ingested with `encrypt=false` (Ferrum's default is encrypted since v0.3.23); raw bytes from storage, `stream_path` `plaintext` |\n"
        "| `crypt4gh_at_rest` | Second `ref_fasta` object (after `encrypt=true` ingest); **server decrypt** on `GET .../stream`, `stream_path` `crypt4gh_decrypt` |\n"
        "| `crypt4gh` | Optional: same URL as `plain` with header `X-Crypt4GH-Public-Key` (PEM is normalized to **one-line base64** in the client). Sent for the **encrypted** object; Ferrum re-wraps only the header for that key (`stream_path` `crypt4gh_rewrap`). Row omitted if skipped. |\n\n"
    )
    lines.append("**DRS micro medians (wall time, seconds):**\n\n")
    lines.append("| Mode | Median (s) |\n|------|------------|\n")
    lines.append(f"| Plain `ref_fasta` | {plain_m} |\n")
    if has_at_rest:
        lines.append(f"| Crypt4GH **at-rest** (server decrypt) | {ar_m} |\n")
    hdr_ok = isinstance(dm.get("crypt4gh"), dict) and not (dm.get("crypt4gh") or {}).get(
        "skipped"
    )
    if hdr_ok and hdr_m != "n/a":
        lines.append(f"| Client header `X-Crypt4GH-Public-Key` | {hdr_m} |\n")
    lines.append("\n")
    if enc_oid:
        lines.append(
            f"**Encrypted `ref_fasta` object id** (at-rest leg): `{enc_oid}` "
            f"(plain-phase mapping snapshot: `results/drs_mapping_phase_plain.json` after `./run --macro`).\n\n"
        )

    # Dataset sizes
    prof = _load_json(root / "results" / "dataset_profile.json")
    if prof and prof.get("ingest_total_bytes", 0) > 0:
        bam = (prof.get("files") or {}).get("input_bam") or {}
        lines.append("**Dataset (local files ingested to DRS):**\n\n")
        lines.append(
            f"| Item | Size |\n|------|------|\n"
            f"| **BAM slice** (`na12878_slice.bam`) | {bam.get('human', 'n/a')} ({bam.get('bytes', 0):,} bytes) |\n"
            f"| **All six ingest objects** (BAM+BAI+ref+ref.fai+truth+tbi) | **{prof.get('ingest_total_human', 'n/a')}** ({prof.get('ingest_total_bytes', 0):,} bytes) |\n\n"
        )
        lines.append(
            f"**Genomic interval:** `{prof.get('interval', 'n/a')}`"
            + (" (synthetic subset)" if prof.get("synthetic_subset") else " (public subset)")
            + ".\n\n"
        )
    else:
        lines.append(
            "**Dataset:** run the demo once to generate `results/dataset_profile.json` "
            f"(or see table above: *{dataset_line}*).\n\n"
        )

    # Engine comparison — omit timings from pre-honesty (--alleles) runs.
    def _honest_engine(row: dict) -> dict:
        if not isinstance(row, dict) or not row:
            return {}
        if row.get("caller_uses_truth_alleles") is not False:
            return {}
        return row

    ec = _load_json(root / "results" / "engine_compare.json") or {}
    cw = _honest_engine(ec.get("cromwell_wdl") or {})
    nf = _honest_engine(ec.get("nextflow") or {})
    lines.append(
        "**Cromwell vs Nextflow** (same `tiny_hc` logic, same DRS objects, same interval):\n\n"
    )
    lines.append(
        "| Engine | TES executor image | Pipeline wall time (s) | WES run id (example) |\n"
        "|--------|-------------------|------------------------|------------------------|\n"
    )
    lines.append(
        f"| **Cromwell** (WDL `tiny_hc.wdl`) | `broadinstitute/cromwell:…` | "
        f"{cw.get('pipeline_elapsed_seconds', '—')} | `{cw.get('wes_run_id', '—')}` |\n"
    )
    lines.append(
        f"| **Nextflow** (`tiny_hc.nf`) | `nextflow/nextflow:24.10.3` (+ GATK container) | "
        f"{nf.get('pipeline_elapsed_seconds', '—')} | `{nf.get('wes_run_id', '—')}` |\n\n"
    )
    if not nf.get("pipeline_elapsed_seconds"):
        lines.append(
            "*Fill the Nextflow row by running* `./run --nextflow` *once; the Cromwell row by a plain* `./run` "
            "*(each run updates* `results/engine_compare.json`*).*\n\n"
        )
    lines.append(
        "Times are **end-to-end per pass** (ingest, DRS micro-bench, WES, hap.py), not GATK-only.\n"
    )
    return "".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--metrics", required=True)
    ap.add_argument("--benchmark", required=True)
    ap.add_argument("--readme", required=True)
    ap.add_argument("--bench-md", required=True)
    ap.add_argument(
        "--repo-root",
        default=None,
        help="Repository root (for synthetic vs real dataset label); defaults to parent of scripts/",
    )
    args = ap.parse_args()

    metrics = json.loads(Path(args.metrics).read_text())
    bench = json.loads(Path(args.benchmark).read_text())
    root = Path(args.repo_root or Path(__file__).resolve().parents[1])
    interval_txt = root / "results" / "interval.txt"
    interval = (
        interval_txt.read_text().strip()
        if interval_txt.is_file()
        else "chr22 (see results/interval.txt)"
    )
    if (root / "data" / "synthetic_manifest.txt").is_file():
        dataset = f"Synthetic GIAB-style subset ({interval}) — pipeline smoke, not a GIAB publication benchmark"
    else:
        dataset = (
            "NA12878 Platinum slice + GIAB HG001 truth (GRCh37), "
            f"{interval} — tiny window pipeline smoke, not a genome-wide GIAB paper result"
        )

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    summary_src = bench.get("summary_source") or bench.get("summary_json", "n/a")
    try:
        sp = Path(str(summary_src))
        if sp.is_absolute():
            summary_src = str(sp.relative_to(root.resolve()))
        else:
            summary_src = str(sp)
    except (ValueError, OSError):
        summary_src = Path(str(summary_src)).name

    dm = metrics.get("drs_micro") or {}
    plain_w = (dm.get("plain") or {}).get("wall_seconds") or {}
    plain_med = plain_w.get("median") if isinstance(plain_w, dict) else None
    drs_n = dm.get("repeat_n", "n/a")
    at_rest = dm.get("crypt4gh_at_rest")
    at_rest_line = ""
    if isinstance(at_rest, dict) and not at_rest.get("skipped") and not at_rest.get("error"):
        aw = at_rest.get("wall_seconds") or {}
        if isinstance(aw, dict) and aw.get("median") is not None:
            at_rest_line = (
                f"| DRS /stream Crypt4GH **at-rest** median (s, ref_fasta, server decrypt) | "
                f"{aw.get('median')} |\n"
            )
    crypt = dm.get("crypt4gh")
    crypt_line = ""
    if isinstance(crypt, dict) and not crypt.get("skipped") and not crypt.get("error"):
        cw = crypt.get("wall_seconds") or {}
        if isinstance(cw, dict) and cw.get("median") is not None:
            crypt_line = (
                f"| DRS /stream client header (`X-Crypt4GH-Public-Key`) median (s) | "
                f"{cw.get('median')} |\n"
            )
    at_rest_med = None
    if isinstance(at_rest, dict) and not at_rest.get("skipped"):
        aw = at_rest.get("wall_seconds") or {}
        if isinstance(aw, dict):
            at_rest_med = aw.get("median")
    crypt_hdr_med = None
    if isinstance(crypt, dict) and not crypt.get("skipped"):
        cw = crypt.get("wall_seconds") or {}
        if isinstance(cw, dict):
            crypt_hdr_med = cw.get("median")
    engine = metrics.get("wes_engine", "wdl")

    p2 = metrics.get("phase2_macro")
    phase2_md = ""
    if isinstance(p2, dict):
        pl = p2.get("plain") or {}
        cr = p2.get("crypt4gh_at_rest") or {}

        def _hp(d):
            h = d.get("hap_py") or {}
            return (
                h.get("precision"),
                h.get("recall"),
                h.get("f1_score"),
            )

        if _hap_withdrawn(bench):
            pp = pr = pf = cp = cr_r = cf = "*withdrawn*"
        else:
            pp, pr, pf = _hp(pl)
            cp, cr_r, cf = _hp(cr)
        eng = (pl.get("wes_engine") or "wdl").strip().lower()
        if eng == "nextflow":
            eng_line = (
                "Same **Nextflow** workflow (`workflows/tiny_hc.nf`), same interval, same hap.py truth"
            )
        else:
            eng_line = (
                "Same **WDL** workflow (`workflows/tiny_hc.wdl`), same interval, same hap.py truth"
            )
        phase2_md = f"""
## Phase 2 macro (plain vs Crypt4GH at-rest ingest)

{eng_line} — two DRS ingests on one stack: **plaintext blobs** (`encrypt=false`; Ferrum encrypts by default since v0.3.23) vs **`encrypt=true`** (node key in `demo/fixtures/crypt4gh-node/`). The engine still localizes via `GET .../stream`; the gateway decrypts at rest when `is_encrypted` (see Ferrum DRS stream handler). Pipeline wall time **includes** ingest, DRS micro-bench, WES, and hap.py.

| Profile | Time (s) | WES run | Precision | Recall | F1 |
|---------|----------|---------|-----------|--------|-----|
| Plain ingest | {pl.get("pipeline_elapsed_seconds", "n/a")} | `{pl.get("wes_run_id", "n/a")}` | {pp} | {pr} | {pf} |
| Crypt4GH at-rest | {cr.get("pipeline_elapsed_seconds", "n/a")} | `{cr.get("wes_run_id", "n/a")}` | {cp} | {cr_r} | {cf} |

Artefacts: `results/benchmark.phase2_plain.json`, `results/benchmark.phase2_crypt4gh.json`, `results/phase2_pass_*.json`, `results/drs_mapping_phase_plain.json` (plain-phase DRS ids), **`results/drs_micro.json`** (merged **after** both passes: `plain` + `crypt4gh_at_rest` + optional `crypt4gh`).
"""

    withdrawn_banner = (
        "> **Claim scope: pipeline smoke.** hap.py numbers are for this slice only — "
        "not a GIAB publication result. Read `docs/CLAIMS.md` and `results/RUN_MANIFEST.json`.\n\n"
    )
    if _hap_withdrawn(bench):
        withdrawn_banner += (
            "> **Withdrawn hap.py concordance.** This artefact does not record "
            "`caller_uses_truth_alleles: false` (or is explicitly `claim_withdrawn`). "
            "Do not cite Precision/Recall/F1. Re-run `./run` on this tree (blind caller).\n\n"
        )
    alleles_cell = (
        "unknown (treat as withdrawn)"
        if bench.get("caller_uses_truth_alleles") is None
        else ("yes — withdrawn" if bench.get("caller_uses_truth_alleles") else "no")
    )
    f1_note = ""
    if (
        not _hap_withdrawn(bench)
        and (root / "data" / "synthetic_manifest.txt").is_file()
        and (bench.get("f1_score") in (0, 0.0) or bench.get("precision") in (0, 0.0))
    ):
        f1_note = (
            "\n*F1/precision 0 on a tiny synthetic slice with a **blind** caller is expected "
            "(GATK may emit no variants). That is not a Ferrum product failure.*\n"
        )

    bench_md = f"""# Benchmark (hap.py)

{withdrawn_banner}Auto-generated by `demo/run.sh` — **do not hand-edit** (regenerated on each pipeline run).

| Field | Value |
|-------|-------|
| Last run | {now} |
| Pipeline wall time (s) | {metrics.get("pipeline_elapsed_seconds", "n/a")} |
| WES engine | {engine} |
| WES run id | `{metrics.get("wes_run_id", "n/a")}` |
| DRS /stream plain median (s, ref_fasta) | {plain_med if plain_med is not None else "n/a"} |
| DRS micro repetitions (n) | {drs_n} |
{at_rest_line}{crypt_line}| Precision | {_hap_cell(bench, "precision")} |
| Recall | {_hap_cell(bench, "recall")} |
| F1 | {_hap_cell(bench, "f1_score")} |
| Caller uses truth `--alleles` | {alleles_cell} |
| Claim scope | {bench.get("claim_scope") or "pipeline_smoke"} |
| Input dataset | {dataset} |
| hap.py metrics | `{summary_src}` |
{f1_note}
## GA4GH components exercised

1. **TRS (descriptor fetch only)** — Dockstore `ga4gh/trs/v2` JSON is cached under `workflows/cached/` and recorded in `results/trs_fetch.json` with `executed: false`. WES runs in-repo `tiny_hc.wdl` / `tiny_hc.nf`, not the Dockstore GATK germline WDL.
2. **DRS** — Files ingested via `POST /api/v1/drs/ingest/file`; the workflow engine localizes `GET .../objects/{{id}}/stream` (Cromwell or Nextflow; raw bytes on the compose network).
3. **WES** — `POST /ga4gh/wes/v1/runs` (WDL or Nextflow + params).
4. **TES** — Ferrum routes WES to `POST /ga4gh/tes/v1/tasks` (Docker backend: Cromwell + nested GATK, or Nextflow with Docker enabled + nested GATK). Stock Ferrum **v0.3.1** (`tes-docker`); see NOTICE.
5. **DRS micro** — `scripts/drs_micro_benchmark.py` times `GET .../objects/{{id}}/stream` (**n = {drs_n}** runs per mode by default). Loopback/compose timing, not a WAN benchmark. **`./run --macro`:** after plain + encrypted ingests, one merged `drs_micro.json` with **`plain`** and **`crypt4gh_at_rest`** (and **`crypt4gh`** if `FERRUM_GA4GH_CRYPT4GH_PUBKEY` is set).
6. **hap.py** — concordance on **this slice only**. Caller does **not** receive `--alleles` truth. Read `results/RUN_MANIFEST.json` before citing numbers.
{_publication_block(root, metrics, dm, dataset)}
{phase2_md}
{generate_africa_section(root)}
"""
    Path(args.bench_md).parent.mkdir(parents=True, exist_ok=True)
    Path(args.bench_md).write_text(bench_md)

    prof = _load_json(root / "results" / "dataset_profile.json")
    bam_h = "n/a"
    if prof:
        bam = (prof.get("files") or {}).get("input_bam") or {}
        bam_h = str(bam.get("human", "n/a"))

    readme = Path(args.readme).read_text()
    hdr_cell = (
        str(crypt_hdr_med)
        if crypt_hdr_med is not None
        else "n/a (set `FERRUM_GA4GH_CRYPT4GH_PUBKEY` for header leg)"
    )
    table = f"""| Metric | Value |
|--------|-------|
| Last `./run` | Pipeline completed on tagged Ferrum (DRS ingest → WES → TES → hap.py) |
| Claim scope | Pipeline smoke — not a GIAB publication result |
| Dataset | {dataset} |
| Caller uses truth `--alleles` | {alleles_cell} |
| hap.py | {_readme_happy_summary(bench, root)} |
| Runtime (demo) | {metrics.get("pipeline_elapsed_seconds", "n/a")} s |
| WES engine | {engine} |
| DRS stream plain `ref_fasta` (median s) | {plain_med if plain_med is not None else "n/a"} |
| DRS stream Crypt4GH **at-rest** (median s, server decrypt) | {at_rest_med if at_rest_med is not None else "n/a (`./run --macro` merges this)"} |
| DRS stream client header `X-Crypt4GH-Public-Key` (median s) | {hdr_cell} |
| DRS micro repetitions (n) | {drs_n} |
| BAM slice (on disk) | {bam_h} |
| WES run | `{metrics.get("wes_run_id", "n/a")}` |
"""
    start = "<!-- GA4GH_BENCHMARK_TABLE_START -->"
    end = "<!-- GA4GH_BENCHMARK_TABLE_END -->"
    if start in readme and end in readme:
        pre, rest = readme.split(start, 1)
        mid, post = rest.split(end, 1)
        readme = f"{pre}{start}\n{table}\n{end}{post}"
    else:
        readme += f"\n\n{start}\n{table}\n{end}\n"
    Path(args.readme).write_text(readme)


if __name__ == "__main__":
    main()
