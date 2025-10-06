#!/usr/bin/env python3
"""Minimal video joiner: recursively find clips under `data/` and concat with ffmpeg.

Usage:
	python main.py -d data -o joined.mp4
"""

from pathlib import Path
import shutil
import subprocess
import sys

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".ts", ".m4v"}


def find_videos_recursive(root: Path):
	return sorted(p for p in root.rglob("*") if p.suffix.lower() in VIDEO_EXTS and p.is_file())


def extract_keyword(p: Path) -> str:
	"""Extract grouping keyword from filename.

	Rule: take the part after the last '-' before the extension. e.g.
	2025-10-05_12-34-01-back.mp4 -> 'back'
	If no hyphen, return empty string.
	"""
	name = p.stem
	if "-" in name:
		return name.split("-")[-1].lower()
	return ""


def main(argv=None):
	import argparse

	p = argparse.ArgumentParser()
	p.add_argument("-d", "--data", type=Path, default=Path("data"))
	p.add_argument("-o", "--outdir", type=Path, default=Path("."), help="directory to write grouped outputs")
	p.add_argument("--dry-run", action="store_true", help="only print groups and commands")
	args = p.parse_args(argv)

	videos = find_videos_recursive(args.data)
	if not videos:
		print(f"No videos found in {args.data}")
		return 2

	# group by keyword
	groups = {}
	for v in videos:
		k = extract_keyword(v)
		if not k:
			continue
		try:
			rel = v.relative_to(args.data)
		except ValueError:
			rel = v.name
		if isinstance(rel, Path):
			rel_parts = rel.parts
		else:
			rel_parts = (rel,)
		dataset = rel_parts[0] if len(rel_parts) > 1 else args.data.name
		groups.setdefault((dataset, k), []).append(v)

	if not groups:
		print("No grouped keywords found in filenames")
		return 2

	args.outdir.mkdir(parents=True, exist_ok=True)

	ffmpeg = shutil.which("ffmpeg")
	if not ffmpeg and not args.dry_run:
		print("ffmpeg not found in PATH; please install ffmpeg")
		return 3

	from tempfile import TemporaryDirectory

	any_failures = False
	for (dataset, key), files in sorted(groups.items()):
		if len(files) < 2:
			continue
		dataset_dir = args.outdir / dataset
		out = dataset_dir / f"{key}_joined.mp4"
		print(f"Dataset '{dataset}', group '{key}': {len(files)} files -> {out}")
		if args.dry_run:
			preview = []
			for f in files[:10]:
				try:
					preview.append(str(f.relative_to(args.data)))
				except ValueError:
					preview.append(f.name)
			print("  files:\n    " + "\n    ".join(preview))
			continue

		dataset_dir.mkdir(parents=True, exist_ok=True)
		with TemporaryDirectory() as td:
			list_file = Path(td) / "files.txt"
			with list_file.open("w", encoding="utf-8") as f:
				for v in files:
					f.write(f"file '{v.resolve()}'\n")
			cmd = [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(list_file), "-c", "copy", str(out)]
			print("  Running:", " ".join(cmd))
			res = subprocess.run(cmd)
			if res.returncode != 0:
				print(f"  ffmpeg failed for group {key} (code {res.returncode})")
				any_failures = True

	return 1 if any_failures else 0


if __name__ == "__main__":
	sys.exit(main())

