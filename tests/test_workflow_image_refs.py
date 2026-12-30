"""Regression check for issue #16: GATK image references must stay consistent.

Cromwell 93 fails with `No coercion defined from ... Containers to 'String?'`
when the WDL names an image as `name:tag@sha256:...`. The WDL therefore names
the tag only, and `demo/run.sh` pulls the pinned digest and tags it. These
tests keep the WDL tag, the digest pin, the prepull line and the Nextflow
container in step, so the WDL path cannot silently drift back.

They are static (no Docker). The live proof is still `./run` (see README).
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _pinned(key: str) -> str:
    for line in (ROOT / "PINNED_VERSIONS.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        if k.strip() == key:
            return v.strip()
    raise AssertionError(f"PINNED_VERSIONS.txt missing {key}")


def _wdl_docker_refs() -> list[str]:
    text = (ROOT / "workflows" / "tiny_hc.wdl").read_text(encoding="utf-8")
    return re.findall(r'^\s*docker:\s*"([^"]+)"', text, flags=re.MULTILINE)


class WorkflowImageRefs(unittest.TestCase):
    def setUp(self) -> None:
        self.gatk_pin = _pinned("GATK-image")
        self.assertRegex(
            self.gatk_pin,
            r"^broadinstitute/gatk:[^@]+@sha256:[0-9a-f]{64}$",
            "GATK-image must be pinned as repo:tag@sha256:<digest>",
        )
        self.gatk_tag_ref = self.gatk_pin.split("@", 1)[0]

    def test_wdl_names_images_without_digest(self) -> None:
        refs = _wdl_docker_refs()
        self.assertTrue(refs, "tiny_hc.wdl has no runtime docker line")
        for ref in refs:
            self.assertNotIn(
                "@sha256:",
                ref,
                f"{ref}: Cromwell 93 cannot resolve name:tag@sha256 (issue #16)",
            )

    def test_wdl_gatk_tag_matches_pin(self) -> None:
        gatk = [r for r in _wdl_docker_refs() if r.startswith("broadinstitute/gatk")]
        self.assertEqual(gatk, [self.gatk_tag_ref])

    def test_run_prepulls_and_tags_the_pinned_digest(self) -> None:
        run_sh = (ROOT / "demo" / "run.sh").read_text(encoding="utf-8")
        self.assertIn(f"prepull {self.gatk_pin}", run_sh)
        # prepull() must keep tagging digest pulls, or Cromwell finds no local tag.
        self.assertIn('docker tag "${repo_tag%:*}@${digest}" "$repo_tag"', run_sh)

    def test_the_pinned_cromwell_is_the_one_that_runs(self) -> None:
        """92 and 93-0232cbd start no container when the hash lookup is off, and Ferrum turns it off."""
        pin = _pinned("Cromwell-image")
        self.assertNotRegex(pin, r":(92|93-0232cbd)$")
        self.assertIn(f"prepull {pin}\n", (ROOT / "demo" / "run.sh").read_text(encoding="utf-8"))
        compose = (ROOT / "demo" / "docker-compose.ga4gh.yml").read_text(encoding="utf-8")
        self.assertIn(f"FERRUM_WES_TES_IMAGE_WDL: {pin}\n", compose)

    def test_nextflow_uses_the_pinned_digest(self) -> None:
        nf = (ROOT / "workflows" / "tiny_hc.nf").read_text(encoding="utf-8")
        self.assertIn(f"container '{self.gatk_pin}'", nf)


if __name__ == "__main__":
    unittest.main()
