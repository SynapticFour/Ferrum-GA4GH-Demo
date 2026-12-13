# For evaluators

No public status is recorded for this demonstration. It is a laptop walkthrough of a pinned Ferrum tag, not a product stage of its own.

## What to read after a run

1. `results/RUN_MANIFEST.json`
2. [WHAT-A-RUN-SHOWS.md](WHAT-A-RUN-SHOWS.md)
3. [CLAIMS.md](CLAIMS.md) and [COVERAGE.md](COVERAGE.md)

A green `./run` is pipeline smoke on the pinned tag. It is not a GIAB publication score, not GA4GH certification, and not a clinical pilot. hap.py cells that used truth `--alleles` and showed F1 1.0 are withdrawn.

## Pin

The `./run` pin is Ferrum **v0.3.25**, commit `4b0f9cdf5c654387f01bb4e5d1f9e42a3a5e9855`, in [PINNED_VERSIONS.txt](../PINNED_VERSIONS.txt). That commit is tag v0.3.25 (suite 2026.12, 13 December 2026). `./run --with-infra` clones ga4gh-infra `e228e83a6458e6a24945305190f5cfae821c6beb` (tag ga4gh-infra-v0.2.15). Ferrum VERSIONS.lock still names ga4gh-infra-v0.2.14, which published no images. Registry: WEB-VERSION-001. The README table is the 10 December 2026 default `./run` (WDL/Cromwell) of this pin: DRS ingest, WES run `01M9G2NAPARQ93ZAVKG2HC4CC7`, TES, and hap.py with F1 0 on the synthetic slice. Nextflow and `./run --macro` were not part of that run. `results/RUN_MANIFEST.json` is written locally and is not committed.

## Security of the demo posture

The gateway reaches Docker through docker-socket-proxy. Nested TES tasks may still receive a host `docker.sock` bind. Do not copy this Compose posture to a hospital network. Details stay in the [README](../README.md).

Contact: [contact@synapticfour.com](mailto:contact@synapticfour.com)
