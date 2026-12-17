# What a run shows

A successful `./run` shows that the laptop stack can ingest files through DRS, submit a WES run that TES executes with Cromwell or Nextflow and GATK, and write a hap.py JSON for that slice.

The numbers in the README table and in [benchmark.md](benchmark.md) are pipeline smoke. They are not a GIAB publication result. A blind caller on the tiny synthetic interval `22:1700-2300` often has F1 0, because GATK may emit no variants. That is expected, not a Ferrum failure. Rows that used truth `--alleles` and reported F1 1.0 are withdrawn (`paper/20260322T1331Z/WITHDRAWN.json`).

## What a run does not show

- Genome-wide GIAB or Platinum concordance.
- Clinical validity.
- GA4GH conformance. That check is [HelixTest](https://github.com/SynapticFour/HelixTest).
- Africa or field features.
- Execution of the Dockstore GATK germline WDL. The file is fetched, not run.
- A certificate, or a clinical pilot. A green run is a technical signal for the pinned Ferrum tag.

## Pin

[PINNED_VERSIONS.txt](../PINNED_VERSIONS.txt) sets `Ferrum-git` to `32515ba6d16c9d8b12ce6689f21c836a7c3e95c8`, which is tag v0.5.0 (17 December 2026). `./run --with-infra` clones ga4gh-infra `cd0d06419040ead5420737b6c7b9ed07d261796c` (tag ga4gh-infra-v0.2.16), the tag Ferrum v0.5.0 VERSIONS.lock names. Registry: WEB-VERSION-001. The README table is the 10 December 2026 default `./run` (WDL/Cromwell) of the earlier v0.3.24 pin: DRS ingest, WES run `01M9G2NAPARQ93ZAVKG2HC4CC7`, TES, and hap.py with F1 0 on the synthetic slice. Nextflow and `./run --macro` were not part of that run. `results/RUN_MANIFEST.json` is written locally and is not committed.

The same file pins ga4gh-infra for `./run --with-infra`. That pin is a separate line. It is not the Ferrum pin.
