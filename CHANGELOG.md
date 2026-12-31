# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

- **The test data have something to find.** The synthetic reference was 500 times A, 500 times C and so on, with the only variant on an edge. A caller cannot place reads there, so precision, recall and F1 were 0 and the documentation called that expected. The reference now looks like a genome, the reads cover it 40 times, and there are two variants, one on both chromosomes and one on a single one. The caller still does not see them. Old test data are replaced by the next `./run`.

- **`./run --macro` runs on GitHub**, on x86_64, for each change to the workflow, the test data or the pins.

- **An older checkout runs again after `git pull`.** The demo keeps its own copy of Ferrum under `.cache/stack` and refused to start when the pin had moved on. The copy now follows the pin. A folder named with `FERRUM_SRC`, or a copy with changes in it, is left alone.

- **The WDL path of `./run` starts its containers again (#16).** With Ferrum v0.3.25 to v0.5.20 the default `./run` ended in `EXECUTOR_ERROR`: Ferrum turns Cromwell's hash lookup off, and Cromwell 93-0232cbd then never gets the image name. The demo now names Cromwell 91. The last recorded run is still the one on v0.3.24; no new `./run` is recorded with this change.

- **Licence texts:** README, NOTICE and `docs/ECOSYSTEM.md` named Ferrum and Ferrum Lab Kit as BUSL-1.1. Both are Apache-2.0 (Ferrum since v0.3.11).

- Pin Ferrum v0.5.7 (`9fde0000`).

- Pin Ferrum v0.5.6 (`6d32cd11`).

- **Pin: Ferrum v0.5.1** (`d82e0da6`) in `PINNED_VERSIONS.txt` and the docs. v0.5.1 filters the DRS object list by access rules, requires read access for `PUT`/`DELETE`, and fixes the built-in RS256/ES256 Passport check. ga4gh-infra stays at v0.2.16.

### Changed

- **Ferrum pin v0.5.0** (`32515ba`). v0.5.0 removes the deprecated `/ga4gh` aliases of Ferrum-only endpoints and the Beacon v0.4.x legacy forms (G7); this demo already uses `/api/v1/drs`, Beacon filters and `/api/v1/beacon/federated/...`. ga4gh-infra stays v0.2.16. No new `./run` recorded.
- **Africa scenarios use Beacon spec forms (ready for Ferrum v0.5.0 / G7).** Pathogen support is detected from `GET /ga4gh/beacon/v2/filtering_terms` (alphanumeric `organism`/`amrGene`/`serotype`/`qScore` or `NCBITaxon:` terms; the v0.3.x `PathoGenFilter` id no longer counts). Organism queries POST a Beacon `organism` filter (the old GET `filters=organism=…` matched nothing since Ferrum v0.4.0). The federated Beacon is detected and queried at `GET /api/v1/beacon/federated/g_variants`; the village-network script reads peers and warnings from `info.federation`.
- **Ferrum pin v0.4.1**, ga4gh-infra v0.2.16 (the tag Ferrum v0.4.1 `VERSIONS.lock` names). DRS ingest and byte stream use Ferrum's API paths `/api/v1/drs/ingest/file` and `/api/v1/drs/objects/{id}/stream` (Ferrum ADR-042); the old places under `/ga4gh/drs/v1` are deprecated in v0.4.x and go away in Ferrum's next release. The stream URL in generated WDL/Nextflow inputs follows. Recorded runs under `docs/paper/` keep the URLs they used. No new `./run` recorded.
- **Ferrum pin v0.3.25** (suite 2026.12): crypt4gh from SynapticFour/crypt4gh-rs, ga4gh-infra v0.2.15 in Ferrum's own `VERSIONS.lock`. No new `./run` recorded; the README table is the v0.3.24 run.
- **Ferrum pin v0.3.24**, ga4gh-infra v0.2.15. No new `./run` recorded.
- **GATK image tag for Cromwell** — `docker pull repo:tag@sha256:…` leaves the image untagged; Cromwell's local hash lookup matches repository and tag and then fails the call (`No coercion defined from … Containers to 'String?'`, EXECUTOR_ERROR). The pre-pull now tags `repo@digest` as `repo:tag`.
- **Workflow image pre-pull on Apple Silicon** — Cromwell and GATK are pulled with `--platform linux/amd64` on arm64 hosts, and a failed pull now prints a warning instead of being silent. Without a local GATK image Cromwell's local hash lookup reported it "not found" and the call failed with `No coercion defined from ... Containers to String?` (EXECUTOR_ERROR), e.g. after `docker system prune -a`.
- **Static docker CLI download** — `ensure_docker_cli_static.sh` asked for `SHA256SUMS`, which download.docker.com does not publish, so a run without a cached CLI stopped with curl 404. It now verifies `docker-<ver>.tgz.sha256` and defaults to 29.10.1 (Docker publishes `.sha256` files only for current releases). `DOCKER_STATIC_VERSION` still overrides.
- **Demo key generation with crypt4gh 1.8** — `ensure-crypt4gh-demo-keys.sh` failed with `TypeError: generate() got an unexpected keyword argument 'callback'` on a fresh venv (crypt4gh 1.8.6 takes `passphrase, comment`). The script now calls either signature. The key stays unencrypted (demo-only, as before).
- **Ferrum pin v0.3.23** (from v0.3.2), ga4gh-infra pin to the commit in Ferrum v0.3.23 `VERSIONS.lock` (v0.2.13). Ferrum now encrypts uploads by default, so every DRS ingest sends `encrypt=true` or `encrypt=false`; without that the "plain" pass would have been encrypted. `drs_micro.json` records `stream_path` (`plaintext`, `crypt4gh_decrypt`, `crypt4gh_rewrap`) per leg, and the `X-Crypt4GH-Public-Key` leg uses the encrypted object (Ferrum re-wraps only encrypted objects). Docs name v0.3.23. No new run is recorded yet.
- **Pi installer** — `install-ferrum-edge.sh` matches Ferrum ADR-026: Raspberry Pi 5, 8 GB, 64-bit, data on USB SSD or NVMe, Ferrum cap 3072 MB.
- **Crypt4GH keys** — `node.sec` / `node.pub` generated at `./run` (gitignored). Previously committed private key is burned. Git history still contains the old blob; **history rewrite is not planned** (accepted residual risk, 2026-08-17).
- **docker-socket-proxy** — pin `tecnativa/docker-socket-proxy:0.3.0` by index digest; `EXEC=0` / `VOLUMES=0` (Ferrum TES uses bollard create/start/logs/pull + `NetworkMode`, not docker exec or the Volumes API). Nested TES may still bind the host socket (`FERRUM_TES_DOCKER_MOUNT_SOCKET=1`). Not a hospital TES posture.
- **`live-run.yml`** — weekly GitHub-hosted schedule paused (it only failed closed with “hosted is not evidence”). `workflow_dispatch` remains. Live proof is `./run` on a workstation with `FERRUM_GA4GH_LIVE_RUN=1`.
- **Ferrum pin v0.3.2** — suite join. Stock checkout, no overlay.
- **Ferrum pin v0.3.1** — stock checkout, `vendor/ferrum-overlay` removed. TES poll and residency hash are upstream.

### Added

- **`docs/PERSONA.md`** — institute persona sheet (what `./run` proved vs not).

### Changed

- **Africa ONT ingest** — `ont_metadata` matches Ferrum v0.3.0 (`format: fastq`, required `source_path`); DRS id from `object_id`.
- **`--with-infra` vendor** — run ga4gh-infra `scripts/prepare-docker-vendor.sh` before compose (Dockerfiles `COPY docker/vendor`; that tree is gitignored).
- **`--with-infra` Passport DRS** — add mock-idp subject as `demo-workspace-01` viewer before Bearer GET (`test-object-1` is workspace-private).
- **Residency overlay** — hash audit timestamps as microsecond Zulu so Postgres `chain_valid` matches stored `timestamptz` (stock Ferrum v0.3.0 `to_rfc3339()` round-trip is false).
- **Honesty / evidence contract** — Caller no longer receives `--alleles` truth. Skip-only Africa/co-deploy is `not_evaluated`, not a pass. Invalid residency `chain_valid` is an error **when `./run --africa`**. Default `./run` probes Africa but does not fail the GA4GH smoke on those scenarios; artefacts (`RUN_MANIFEST.json`) are always written.
- **Ferrum pin** — `PINNED_VERSIONS.txt` tracks Ferrum **v0.3.0** (`6444469…`). Overlay rebased on that tag (honest WES poll, keep 0.3 workdir logs). Default clone path `.cache/stack/Ferrum` so `--with-infra` monorepo context works.
- **Overlay** — Removed HelixTest WES poll delay. Executor images pinned (no `:latest` on WDL/NF path). Overlay SPDX/NOTICE (BUSL-1.1). Ferrum and ga4gh-infra git pins are a hard fail unless `FERRUM_GA4GH_ALLOW_UNPINNED=1`. Canonical env `FERRUM_SRC`.
- **CI** — unittest in CI; CodeQL Python only; dependency-review fail-closed; Dependabot for GitHub Actions restored.
- **Village / Pi** — No fake netem, no `ga4gh_compliant: true`, no `curl|bash` / `get.docker.com|sh`. `:latest` refused.
- **`FERRUM_SRC` alias** — `demo/run.sh` accepts documented `FERRUM_SRC` as well as `FERUM_SRC`.
- **Architecture honesty** — Phase 4 CI is syntax-only; live stack remains local (`./run`).
- **gatk-rs Alpha** — `:latest` / empty image refused unless `FERRUM_GA4GH_ALLOW_LATEST=1`. Not the evidence path.

### Security

- Static HTTP serves `workflows/` only (not repo root / Crypt4GH keys).
- Docker static CLI verified against `download.docker.com` SHA256SUMS.

### Added

- **`docs/CLAIMS.md` / `docs/OUTPUTS.md` / example `RUN_MANIFEST.json`** — claim vs evidence; what `./run` writes.
- **Unit tests** — evidence contract, residency chain, feature probes, caller honesty, docs honesty, withdrawn paper JSON.
- **Coverage map + evidence smokes** — [docs/COVERAGE.md](docs/COVERAGE.md), `PINNED_VERSIONS.txt`, `make smoke-syntax` / `smoke-evidence` / `smoke-evidence-strict`.
- **Optional `--gatk-rs` path** — Nextflow workflow `workflows/tiny_hc_gatk_rs.nf` (Alpha). Soft-skips when image missing or unpinned. Default Broad GATK unchanged.

### Fixed

- **`demo/run.sh`** — Run `compose_metrics.py` before `update_engine_compare.py` so `results/engine_compare.json` reflects the current pass.
- **`--with-infra` clone** — pin checked before clone; existing checkout must match `GA4GH-INFRA-git=`.
