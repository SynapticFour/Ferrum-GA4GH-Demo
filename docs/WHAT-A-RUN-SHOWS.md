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

[PINNED_VERSIONS.txt](../PINNED_VERSIONS.txt) sets `Ferrum-git` to `5b0156d39afa4e5f5432348530b3442976d61f5a`, which is Ferrum tag v0.3.23. That pin is deliberate. Registry: WEB-VERSION-001. It is the demo pin. It was the newest Ferrum tag when the pin moved (9 December 2026); later tags and the default branch are not covered until the pin moves again. It is not "current Ferrum is v0.3.23".

The same file pins ga4gh-infra for `./run --with-infra`. That pin is a separate line. It is not the Ferrum pin.
