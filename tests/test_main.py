from pathlib import Path

import pytest

import main


def test_extract_keyword_returns_suffix_lowercase():
	assert main.extract_keyword(Path("2025-10-05_12-34-01-Back.mp4")) == "back"


def test_extract_keyword_without_hyphen_returns_empty():
	assert main.extract_keyword(Path("clip123.mp4")) == ""


def test_find_videos_recursive_filters_non_video(tmp_path: Path):
	clips_dir = tmp_path / "clips"
	clips_dir.mkdir()
	video1 = clips_dir / "001-front.mp4"
	video2 = clips_dir / "002-front.MOV"
	not_video = clips_dir / "notes.txt"
	video1.write_bytes(b"00")
	video2.write_bytes(b"00")
	not_video.write_text("hello", encoding="utf-8")

	found = main.find_videos_recursive(clips_dir)
	assert video1 in found
	assert video2 in found
	assert not_video not in found


@pytest.mark.parametrize(
	"filenames, expected_return",
	[
		(
			[
				"2025-10-05_00-00-00-back.mp4",
				"2025-10-05_00-01-00-back.mp4",
			],
			0,
		),
		(["single-back.mp4"], 0),
	],
)
def test_main_dry_run_groups_by_keyword(tmp_path: Path, filenames, expected_return, capsys):
	data_dir = tmp_path / "data"
	group_dir = data_dir / "session"
	group_dir.mkdir(parents=True)
	for name in filenames:
		(group_dir / name).write_bytes(b"00")

	outdir = tmp_path / "outputs"

	code = main.main([
		"-d",
		str(data_dir),
		"-o",
		str(outdir),
		"--dry-run",
	])

	captured = capsys.readouterr().out

	assert outdir.exists()
	assert code == expected_return
	if len(filenames) >= 2:
		expected_out = outdir / "session" / "joinedVideos" / "back_joined.mp4"
		assert "Dataset 'session', group 'back'" in captured
		assert str(expected_out) in captured
		assert "session/2025-10-05_00-00-00-back.mp4" in captured
	else:
		assert "Dataset 'session', group 'back'" not in captured


def test_main_dry_run_files_in_root_use_data_name(tmp_path: Path, capsys):
	data_dir = tmp_path / "data"
	data_dir.mkdir()
	(data_dir / "2025-back.mp4").write_bytes(b"00")
	(data_dir / "2025-back2.mp4").write_bytes(b"00")
	outdir = tmp_path / "outputs"

	code = main.main([
		"-d",
		str(data_dir),
		"-o",
		str(outdir),
		"--dry-run",
	])

	captured = capsys.readouterr().out

	assert code == 0
	assert "Dataset 'data', group 'back'" in captured
	assert str(outdir / "data" / "joinedVideos" / "back_joined.mp4") in captured
