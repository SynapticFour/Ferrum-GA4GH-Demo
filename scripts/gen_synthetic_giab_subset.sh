#!/usr/bin/env bash
# Tiny synthetic chr22-style slice: reference, BAM, truth VCF, confident BED (host Python + container samtools/bcftools).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="${DATA_DIR:-$ROOT/data}"
mkdir -p "$DATA"
SAMTOOLS_IMAGE="${SAMTOOLS_IMAGE:-quay.io/biocontainers/samtools:1.20--h50ea8bc_0}"
BCFTOOLS_IMAGE="${BCFTOOLS_IMAGE:-quay.io/biocontainers/bcftools:1.20--h8b25389_0}"
PLATFORM="${DOCKER_PLATFORM:---platform linux/amd64}"

python3 - "$DATA" <<'PY'
import random, sys
from pathlib import Path

data = Path(sys.argv[1])
rng = random.Random(22)
length, read_len, depth = 4000, 100, 40


def base(previous):
    """Like a genome in what a caller needs: every place is unique, no letter more than three times
    in a row. Earlier test data were 500 times A, then 500 times C and so on, with the variant on the
    edge. No caller that assembles reads can place anything there, so the result was always 0."""
    choice = rng.choices("ACGT", (29, 21, 21, 29))[0]
    return base(previous) if previous[-3:] == choice * 3 else choice


seq = ""
while len(seq) < length:
    seq += base(seq)

# Position (from 1) and genotype. Both lie far enough from each other for every read to hold one.
truth = {1950: "1/1", 2110: "0/1"}
alt = {pos: {"A": "G", "G": "A", "C": "T", "T": "C"}[seq[pos - 1]] for pos in truth}

fa = data / "ref_slice.fa"
fa.write_text(">22\n" + "\n".join(seq[i : i + 60] for i in range(0, len(seq), 60)) + "\n")

first, last = 1600, 2400
reads = []
for n in range((last - first) * depth // read_len):
    start = rng.randint(first, last - read_len)
    carries = rng.random() < 0.5  # which of the two chromosomes this read is from
    read = list(seq[start - 1 : start - 1 + read_len])
    for pos, genotype in truth.items():
        if 0 <= pos - start < read_len and (genotype == "1/1" or carries):
            read[pos - start] = alt[pos]
    for i in range(read_len):  # one wrong letter in 500, as a sequencer makes them
        if rng.random() < 0.002:
            read[i] = rng.choice("ACGT")
    reads.append((start, n, rng.choice((0, 16)), "".join(read)))
sam = [
    "@HD\tVN:1.6\tSO:coordinate",
    f"@SQ\tSN:22\tLN:{length}",
    "@RG\tID:rg1\tSM:NA12878\tPL:ILLUMINA\tLB:synthetic",
]
sam += [
    f"r{n}\t{flag}\t22\t{start}\t60\t{read_len}M\t*\t0\t0\t{read}\t{'I' * read_len}\tRG:Z:rg1"
    for start, n, flag, read in sorted(reads)
]
(data / "reads.sam").write_text("\n".join(sam) + "\n")

vcf = [
    "##fileformat=VCFv4.2",
    f"##contig=<ID=22,length={length}>",
    '##FORMAT=<ID=GT,Number=1,Type=String,Description="Genotype">',
    "#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSAMPLE",
]
vcf += [f"22\t{pos}\t.\t{seq[pos - 1]}\t{alt[pos]}\t60\t.\t.\tGT\t{gt}" for pos, gt in truth.items()]
(data / "truth_raw.vcf").write_text("\n".join(vcf) + "\n")

(data / "bench_slice.bed").write_text("22\t1699\t2300\n")
(data / "synthetic_manifest.txt").write_text(
    "synthetic=2 chrom=22 " + " ".join(f"{pos}{seq[pos - 1]}>{alt[pos]}:{gt}" for pos, gt in truth.items()) + "\n"
)
PY

docker run --rm $PLATFORM --user "$(id -u):$(id -g)" -v "$DATA:/work" "$SAMTOOLS_IMAGE" \
  sh -ceu "samtools faidx /work/ref_slice.fa && samtools view -b -o /work/na12878_slice.bam /work/reads.sam && samtools sort -o /work/na12878_slice.sorted.bam /work/na12878_slice.bam && mv /work/na12878_slice.sorted.bam /work/na12878_slice.bam && samtools index /work/na12878_slice.bam"

docker run --rm $PLATFORM --user "$(id -u):$(id -g)" -v "$DATA:/work" "$BCFTOOLS_IMAGE" \
  sh -ceu "bcftools view -Oz -o /work/truth_slice.vcf.gz /work/truth_raw.vcf && tabix -f /work/truth_slice.vcf.gz"

echo "[synth] wrote synthetic GIAB-style subset in $DATA"
