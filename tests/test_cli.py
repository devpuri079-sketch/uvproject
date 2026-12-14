import json

from uvproject.cli import main


def test_main_accepts_arguments_and_saves_result(tmp_path, capsys) -> None:
    config_path = tmp_path / "master.json"
    config_path.write_text(
        '{"department_code":"DEV","id_prefix":"PRJ","threshold":100}',
        encoding="utf-8",
    )
    output_dir = tmp_path / "output"

    exit_code = main(
        [
            "--operator",
            "佐藤花子",
            "--case-code",
            "case7",
            "--target-date",
            "2026-12-06",
            "--priority",
            "normal",
            "--config",
            str(config_path),
            "--output-dir",
            str(output_dir),
        ]
    )

    captured = capsys.readouterr()
    saved_path = output_dir / "PRJ-DEV-CASE7-20261206.json"
    assert exit_code == 0
    assert "保存しました" in captured.out
    assert json.loads(saved_path.read_text(encoding="utf-8"))["input"]["operator"] == "佐藤花子"


def test_main_reports_business_error_without_creating_archive(tmp_path, capsys) -> None:
    config_path = tmp_path / "master.json"
    config_path.write_text(
        '{"department_code":"DEV","id_prefix":"PRJ","threshold":20}',
        encoding="utf-8",
    )
    output_dir = tmp_path / "output"

    exit_code = main(
        [
            "--operator",
            "佐藤花子",
            "--case-code",
            "CASE7",
            "--target-date",
            "2026-12-06",
            "--priority",
            "urgent",
            "--config",
            str(config_path),
            "--output-dir",
            str(output_dir),
        ]
    )

    captured = capsys.readouterr()
    assert exit_code == 2
    assert "しきい値" in captured.err
    assert not output_dir.exists()
