# For evaluators

No public status is recorded for this demonstration. It is a laptop walkthrough of a pinned Ferrum tag, not a product stage of its own.

## What to read after a run

1. `results/RUN_MANIFEST.json`
2. [WHAT-A-RUN-SHOWS.md](WHAT-A-RUN-SHOWS.md)
3. [CLAIMS.md](CLAIMS.md) and [COVERAGE.md](COVERAGE.md)

A green `./run` is pipeline smoke on the pinned tag. It is not a GIAB publication score, not GA4GH certification, and not a clinical pilot. hap.py cells that used truth `--alleles` and showed F1 1.0 are withdrawn.

## Pin

The `./run` pin is Ferrum **v0.3.23**, commit `5b0156d39afa4e5f5432348530b3442976d61f5a`, in [PINNED_VERSIONS.txt](../PINNED_VERSIONS.txt). That pin is deliberate. Registry: WEB-VERSION-001. The website sentence is this demo pin. It was the newest Ferrum tag when the pin moved (9 December 2026). Later tags and the default branch are not covered until the pin moves again. The pin is not "current Ferrum is v0.3.23".

## Security of the demo posture

The gateway reaches Docker through docker-socket-proxy. Nested TES tasks may still receive a host `docker.sock` bind. Do not copy this Compose posture to a hospital network. Details stay in the [README](../README.md).

Contact: [contact@synapticfour.com](mailto:contact@synapticfour.com)
