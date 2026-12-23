#!/usr/bin/env python3
"""
Build large benchmark datasets (default: 1 GB and 2 GB) by tiling an existing
dataset file (default: data/text_500mb.txt) on clean newline boundaries.

Why tile from existing data?
  - Fast (streams in 4 MB binary chunks; builds 1 GB + 2 GB in a few seconds)
  - Preserves the exact same vocabulary and Zipfian word distribution as 500 MB
  - Checks free disk space first to avoid filling the drive
"""
import argparse
import os
import shutil
import time
from pathlib import Path

CHUNK_BYTES = 4 * 1024 * 1024  # 4 MB streaming buffer


def find_default_source(data_dir):
    """Pick data/text_500mb.txt if present, otherwise the largest text_*mb.txt file."""
    preferred = Path(data_dir) / "text_500mb.txt"
    if preferred.exists():
        return preferred

    candidates = sorted(
        Path(data_dir).glob("text_*mb.txt"),
        key=lambda p: p.stat().st_size,
        reverse=True,
    )
    if not candidates:
        raise FileNotFoundError(
            "No existing dataset found in {}. Run code/generate_dataset.py first.".format(data_dir)
        )
    return candidates[0]


def build_tiled_dataset(source_path, output_path, target_mb, force=False):
    """Stream-copy source_path repeatedly until output_path reaches target_mb MB on a line boundary."""
    target_bytes = target_mb * 1024 * 1024
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if output_path.exists() and not force:
        existing = output_path.stat().st_size
        if abs(existing - target_bytes) <= 1024 * 1024:
            print(
                "Skipping {} (already exists: {:.2f} MB; use --force to rebuild)".format(
                    output_path, existing / (1024.0 * 1024.0)
                )
            )
            return output_path

    # Check available disk space before writing (leave at least 1 GB safety buffer)
    free_bytes = shutil.disk_usage(str(output_path.parent)).free
    needed_bytes = target_bytes + 1024 * 1024 * 1024
    if free_bytes < needed_bytes:
        raise RuntimeError(
            "Not enough free disk space in {} to create {} MB file "
            "(free: {:.2f} GB, recommended >= {:.2f} GB). "
            "Free space or pass --output-dir on another drive (e.g. D:).".format(
                output_path.parent,
                target_mb,
                free_bytes / (1024.0 ** 3),
                needed_bytes / (1024.0 ** 3),
            )
        )

    t0 = time.perf_counter()
    written = 0
    with open(output_path, "wb") as out_f:
        while written < target_bytes:
            with open(source_path, "rb") as src_f:
                while written < target_bytes:
                    remaining = target_bytes - written
                    chunk = src_f.read(min(CHUNK_BYTES, remaining))
                    if not chunk:
                        break

                    # If this is the final partial chunk, trim cleanly to the last newline
                    if len(chunk) == remaining and not chunk.endswith(b"\n"):
                        last_nl = chunk.rfind(b"\n")
                        if last_nl > 0:
                            chunk = chunk[: last_nl + 1]
                        out_f.write(chunk)
                        written += len(chunk)
                        break

                    out_f.write(chunk)
                    written += len(chunk)
                else:
                    break
            if written >= target_bytes - 4096:
                break

    elapsed = time.perf_counter() - t0
    actual_mb = output_path.stat().st_size / (1024.0 * 1024.0)
    print(
        "Built {} ({:.2f} MB) from {} in {:.2f}s".format(
            output_path, actual_mb, source_path.name, elapsed
        )
    )
    return output_path


def main():
    parser = argparse.ArgumentParser(
        description="Generate 1 GB (1024 MB) and 2 GB (2048 MB) datasets from existing data."
    )
    parser.add_argument(
        "--sizes",
        nargs="+",
        type=int,
        default=[1024, 2048],
        help="Target dataset sizes in MB (default: 1024 2048 for 1 GB and 2 GB)",
    )
    parser.add_argument(
        "--source",
        default=None,
        help="Existing source text file (default: data/text_500mb.txt)",
    )
    parser.add_argument(
        "--output-dir",
        default="data",
        help="Output directory for generated files (default: data)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing target dataset files",
    )
    args = parser.parse_args()

    source_path = Path(args.source) if args.source else find_default_source(args.output_dir)
    if not source_path.exists():
        raise FileNotFoundError("Source file not found: {}".format(source_path))

    for size_mb in args.sizes:
        out_path = Path(args.output_dir) / "text_{}mb.txt".format(size_mb)
        build_tiled_dataset(source_path, out_path, size_mb, force=args.force)


if __name__ == "__main__":
    main()
