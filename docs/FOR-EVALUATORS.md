# For evaluators

No public status is recorded for this demonstration. It is a laptop walkthrough of a pinned Ferrum tag, not a product stage of its own.

## What to read after a run

1. `results/RUN_MANIFEST.json`
2. [WHAT-A-RUN-SHOWS.md](WHAT-A-RUN-SHOWS.md)
3. [CLAIMS.md](CLAIMS.md) and [COVERAGE.md](COVERAGE.md)

A green `./run` is pipeline smoke on the pinned tag. It is not a GIAB publication score, not GA4GH certification, and not a clinical pilot. hap.py cells that used truth `--alleles` and showed F1 1.0 are withdrawn.

## Pin

The `./run` pin is Ferrum **v0.5.10**, commit `6706c7b04e7d8d67077adba9fb2e5b20b86fc185`, in [PINNED_VERSIONS.txt](../PINNED_VERSIONS.txt). That commit is tag v0.5.10 (21 December 2026). `./run --with-infra` clones ga4gh-infra `d7aebc948a58e5945274755033d7649b90803188` (tag ga4gh-infra-v0.2.17), the tag Ferrum v0.5.10 VERSIONS.lock names. Registry: WEB-VERSION-001. The README table is the 10 December 2026 default `./run` (WDL/Cromwell) of the earlier v0.3.24 pin: DRS ingest, WES run `01M9G2NAPARQ93ZAVKG2HC4CC7`, TES, and hap.py with F1 0 on the synthetic slice. Nextflow and `./run --macro` were not part of that run. `results/RUN_MANIFEST.json` is written locally and is not committed.

## Security of the demo posture

The gateway reaches Docker through docker-socket-proxy. Nested TES tasks may still receive a host `docker.sock` bind. Do not copy this Compose posture to a hospital network. Details stay in the [README](../README.md).

Contact: [contact@synapticfour.com](mailto:contact@synapticfour.com)
