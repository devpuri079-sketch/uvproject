"""Command-line presentation layer."""

import argparse
import sys
from pathlib import Path

from uvproject.application import (
    BusinessRuleError,
    create_archive_payload,
    process,
)
from uvproject.infrastructure import (
    ArchiveError,
    ConfigurationError,
    load_master_config,
    write_archive,
)
from uvproject.models import InputValidationError, UserInput

DEFAULT_CONFIG_PATH = Path("samples/master.json")
DEFAULT_OUTPUT_DIR = Path("output")
PROMPTS = (
    ("担当者名", "operator"),
    ("案件コード", "case_code"),
    ("処理対象日 (YYYY-MM-DD)", "target_date"),
    ("優先度区分 (normal/urgent)", "priority"),
)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="業務データを検証・加工し、JSONアーカイブとして保存します。"
    )
    parser.add_argument("--operator", help="担当者名")
    parser.add_argument("--case-code", help="案件コード（英数字）")
    parser.add_argument("--target-date", help="処理対象日（YYYY-MM-DD）")
    parser.add_argument("--priority", choices=("normal", "urgent"), help="優先度区分")
    parser.add_argument(
        "--config", type=Path, default=DEFAULT_CONFIG_PATH, help="外部マスタJSON"
    )
    parser.add_argument(
        "--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR, help="保存先ディレクトリ"
    )
    return parser


def _collect_input(args: argparse.Namespace) -> UserInput:
    values = {
        "operator": args.operator,
        "case_code": args.case_code,
        "target_date": args.target_date,
        "priority": args.priority,
    }
    for label, key in PROMPTS:
        if values[key] is None:
            values[key] = input(f"{label}: ").strip()
    return UserInput.create(**values)


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        user_input = _collect_input(args)
        master = load_master_config(args.config)
        record = process(user_input, master)
        filename = f"{record.management_id}.json"
        saved_path = write_archive(
            create_archive_payload(user_input, master, record),
            args.output_dir,
            filename,
        )
    except (InputValidationError, ConfigurationError, BusinessRuleError) as error:
        print(f"エラー: {error}", file=sys.stderr)
        return 2
    except (ArchiveError, OSError) as error:
        print(f"エラー: {error}", file=sys.stderr)
        return 3
    except EOFError:
        print("エラー: 入力が終了しました。", file=sys.stderr)
        return 2

    print(f"結果を保存しました: {saved_path}")
    print(record.summary)
    return 0
