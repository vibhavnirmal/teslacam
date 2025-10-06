# Video Joiner

This small utility finds Tesla-style video clips in the `data/` folder, groups them by their trailing keyword (e.g., `back`, `front`, `left_repeater`), and joins each group into its own output file using `ffmpeg`'s concat stream copy.

## Requirements

- Python 3.8+
- System `ffmpeg` available on the `PATH`

There are no Python package dependencies; the included `requirements.txt` simply documents that only FFmpeg is required.

## Usage

```bash
# Show the planned concat commands without running ffmpeg
python main.py --dry-run

# Join real files, writing outputs into ./joined_outputs
python main.py -d data -o joined_outputs
```

Flags:

- `-d / --data`: path to the folder with video clips (default: `data/`). The script searches recursively.
- `-o / --outdir`: directory where joined clips will be written (default: current directory). It is created automatically if missing.
- `--dry-run`: print the groups and the `ffmpeg` commands without executing them.

Outputs are written to `<outdir>/<dataset>/joinedVideos/<keyword>_joined.mp4`, where `<dataset>` is the top-level folder inside your `data` tree (for example `2025-10-05_12-44-00`) and `<keyword>` is the trailing part of each filename (for example `back`). If clips live directly inside the data directory, the dataset name falls back to the data folder's name.

Each output file is named `<keyword>_joined.mp4`, where `<keyword>` is the portion of the original filename after the last dash (e.g., `2025-10-05_12-34-01-back.mp4` → `back_joined.mp4`). Files without a trailing keyword are ignored.

## Running tests

```bash
python3 -m pytest
```

Tests exercise the keyword extraction, file discovery, and dry-run grouping logic. Install `pytest` if it is not already available in your environment.
