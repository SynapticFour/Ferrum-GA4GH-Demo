"""Caller workflows must not force truth alleles."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _command_without_comments(text: str) -> str:
    """Extract runnable command text, dropping comment lines."""
    bodies: list[str] = []
    for m in re.finditer(r"command\s*<<<(.*?)>>>", text, re.S):
        bodies.append(m.group(1))
    # Nextflow / shell: keep non-comment lines that look like gatk invocations.
    if not bodies:
        bodies.append(text)
    out: list[str] = []
    for body in bodies:
        for ln in body.splitlines():
            stripped = ln.strip()
            if stripped.startswith("#") or stripped.startswith("//"):
                continue
            out.append(ln)
    return "\n".join(out)


class TestCallerHonesty(unittest.TestCase):
    def test_wdl_and_nf_do_not_pass_alleles(self):
        for rel in (
            "workflows/tiny_hc.wdl",
            "workflows/tiny_hc.nf",
            "workflows/tiny_hc_gatk_rs.nf",
        ):
            text = (ROOT / rel).read_text(encoding="utf-8")
            cmd = _command_without_comments(text)
            self.assertNotIn("--alleles", cmd, rel)
            self.assertNotIn("--minimum-mapping-quality 0", cmd, rel)
            self.assertNotIn("--min-mapping-quality 0", cmd, rel)
            self.assertNotIn("gatkr/gatk-rs:latest", text, rel)

    def test_stock_pin_does_not_rsync_overlay(self):
        run_sh = (ROOT / "demo/run.sh").read_text(encoding="utf-8")
        self.assertNotIn("vendor/ferrum-overlay", run_sh)
        self.assertNotIn("rsync -a", run_sh)
        self.assertFalse((ROOT / "vendor/ferrum-overlay").exists())
        # The point of this line is that a stock pin names a Ferrum commit at all -- that
        # the harness clones a pinned revision instead of an overlay. It used to name
        # 6706c7b0 (v0.5.10) in full, so it had to be hand-edited on every Ferrum bump and
        # was found by failing on the move to v0.5.17, seven releases later. A test of this
        # harness should not carry a copy of someone else's release number.
        pin = (ROOT / "PINNED_VERSIONS.txt").read_text(encoding="utf-8")
        ferrum = [l for l in pin.splitlines() if l.startswith("Ferrum-git=")]
        self.assertEqual(len(ferrum), 1, "exactly one Ferrum-git pin")
        sha = ferrum[0].split("=", 1)[1].strip()
        self.assertRegex(sha, r"^[0-9a-f]{40}$", "a full commit sha, not a tag or a branch")


if __name__ == "__main__":
    unittest.main()
