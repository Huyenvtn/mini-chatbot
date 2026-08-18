from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from scrape.config import LOGS_DIR
from scrape.run import scrape_articles
from upload.upload_files import hash_file, load_upload_state, upload_selected_markdown_files


@dataclass
class FileChanges:
    new_files: list[Path]
    changed_files: list[Path]
    unchanged_files: list[Path]
    gone_slugs: list[str]


def compare_with_last_run(local_files: list[Path], known_files: dict) -> FileChanges:
    new_files: list[Path] = []
    changed_files: list[Path] = []
    unchanged_files: list[Path] = []
    seen_this_run: set[str] = set()

    for article_file in local_files:
        slug = article_file.stem
        seen_this_run.add(slug)
        last_record = known_files.get(slug)
        latest_hash = hash_file(article_file)

        if not last_record:
            new_files.append(article_file)
            continue

        if last_record.get("content_hash") != latest_hash:
            changed_files.append(article_file)
        else:
            unchanged_files.append(article_file)

    gone_slugs = sorted(set(known_files.keys()) - seen_this_run)
    return FileChanges(
        new_files=new_files,
        changed_files=changed_files,
        unchanged_files=unchanged_files,
        gone_slugs=gone_slugs,
    )


def write_run_log(changes: FileChanges, uploaded_count: int, log_file: Path) -> None:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    log_file.write_text(
        json.dumps(
            {
                "run_at": datetime.now(timezone.utc).isoformat(),
                "added": len(changes.new_files),
                "updated": len(changes.changed_files),
                "skipped": len(changes.unchanged_files),
                "removed": len(changes.gone_slugs),
                "uploaded": uploaded_count,
            },
            indent=2,
        ),
        encoding="utf-8",
    )


def main() -> int:
    scrape_result = scrape_articles()
    local_files = sorted(scrape_result.output_dir.glob("*.md"))

    last_run = load_upload_state()
    known_files = last_run.get("files", {})
    changes = compare_with_last_run(local_files, known_files)

    files_that_need_upload = changes.new_files + changes.changed_files
    uploaded_count = 0

    if files_that_need_upload:
        upload_result = upload_selected_markdown_files(files_that_need_upload)
        uploaded_count = upload_result.files_uploaded

    write_run_log(
        changes=changes,
        uploaded_count=uploaded_count,
        log_file=LOGS_DIR / "last_sync.json",
    )

    print(f"Added: {len(changes.new_files)}")
    print(f"Updated: {len(changes.changed_files)}")
    print(f"Skipped: {len(changes.unchanged_files)}")
    print(f"Removed: {len(changes.gone_slugs)}")
    print(f"Uploaded: {uploaded_count}")
    print(f"Log saved: {LOGS_DIR / 'last_sync.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
