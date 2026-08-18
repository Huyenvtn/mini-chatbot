from __future__ import annotations

import argparse
import hashlib
import json
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import tiktoken
from openai import OpenAI

from scrape.config import (
    ARTICLES_DIR,
    LOGS_DIR,
    ROOT,
    STATE_PATH,
    openai_api_key,
    vector_store_id,
)

VECTOR_STORE_NAME = "mini-chatbot-optisigns"
BATCH_SIZE = 100
CHUNK_SIZE_TOKENS = 800
ENCODING = "cl100k_base"


@dataclass
class UploadResult:
    vector_store_id: str
    files_uploaded: int
    chunks_estimated: int
    output_log: Path


def estimate_chunks(text: str, chunk_size: int = CHUNK_SIZE_TOKENS) -> int:
    encoder = tiktoken.get_encoding(ENCODING)
    token_count = len(encoder.encode(text))
    if token_count == 0:
        return 0
    return (token_count + chunk_size - 1) // chunk_size


def hash_file(file_path: Path) -> str:
    return hashlib.sha256(file_path.read_bytes()).hexdigest()


def load_upload_state() -> dict:
    if not STATE_PATH.exists():
        return {"files": {}}
    return json.loads(STATE_PATH.read_text(encoding="utf-8"))


def save_upload_state(upload_state: dict) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(upload_state, indent=2), encoding="utf-8")


def get_or_create_vector_store(client: OpenAI) -> str:
    existing_id = vector_store_id()
    if existing_id:
        client.vector_stores.retrieve(existing_id)
        return existing_id

    vector_store = client.vector_stores.create(name=VECTOR_STORE_NAME)
    print(f"Created vector store: {vector_store.id}")
    print(f"Add to .env: VECTOR_STORE_ID={vector_store.id}")
    return vector_store.id


def wait_until_indexed(client: OpenAI, vector_store_id: str, timeout_seconds: int = 600) -> None:
    deadline = time.time() + timeout_seconds
    while time.time() < deadline:
        vector_store = client.vector_stores.retrieve(vector_store_id)
        file_counts = vector_store.file_counts
        in_progress = file_counts.in_progress if file_counts else 0
        if in_progress == 0:
            return
        time.sleep(2)
    raise TimeoutError(f"Vector store {vector_store_id} still indexing after {timeout_seconds}s")


def upload_markdown_files(
    articles_dir: Path | None = None,
    limit: int | None = None,
) -> UploadResult:
    source_dir = articles_dir or ARTICLES_DIR
    markdown_files = sorted(source_dir.glob("*.md"))
    if not markdown_files:
        raise RuntimeError(f"No markdown files found in {source_dir}. Run: python -m scrape")
    if limit is not None:
        markdown_files = markdown_files[:limit]

    return upload_selected_markdown_files(markdown_files)


def upload_selected_markdown_files(markdown_files: list[Path]) -> UploadResult:
    if not markdown_files:
        raise RuntimeError("No markdown files to upload.")

    client = OpenAI(api_key=openai_api_key())
    target_vector_store_id = get_or_create_vector_store(client)
    upload_state = load_upload_state()
    upload_state["vector_store_id"] = target_vector_store_id

    openai_file_ids: list[str] = []
    chunks_estimated = 0

    for file_path in markdown_files:
        markdown_text = file_path.read_text(encoding="utf-8")
        chunks_estimated += estimate_chunks(markdown_text)

        with file_path.open("rb") as file_handle:
            uploaded_file = client.files.create(file=file_handle, purpose="assistants")

        openai_file_ids.append(uploaded_file.id)
        slug = file_path.stem
        upload_state["files"][slug] = {
            "openai_file_id": uploaded_file.id,
            "content_hash": hash_file(file_path),
            "local_path": str(file_path.relative_to(ROOT)),
        }

    for start in range(0, len(openai_file_ids), BATCH_SIZE):
        file_ids_batch = openai_file_ids[start : start + BATCH_SIZE]
        batch = client.vector_stores.file_batches.create_and_poll(
            vector_store_id=target_vector_store_id,
            file_ids=file_ids_batch,
        )
        completed = batch.file_counts.completed if batch.file_counts else len(file_ids_batch)
        print(f"Batch {start // BATCH_SIZE + 1}: embedded {completed} files")

    wait_until_indexed(client, target_vector_store_id)
    save_upload_state(upload_state)

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    log_path = LOGS_DIR / "last_upload.json"
    upload_log = {
        "run_at": datetime.now(timezone.utc).isoformat(),
        "vector_store_id": target_vector_store_id,
        "files_uploaded": len(markdown_files),
        "chunks_estimated": chunks_estimated,
        "chunking_strategy": f"OpenAI auto (~{CHUNK_SIZE_TOKENS} tokens/chunk)",
    }
    log_path.write_text(json.dumps(upload_log, indent=2), encoding="utf-8")

    return UploadResult(
        vector_store_id=target_vector_store_id,
        files_uploaded=len(markdown_files),
        chunks_estimated=chunks_estimated,
        output_log=log_path,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Upload Markdown articles to OpenAI Vector Store")
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Debug: upload only N markdown files",
    )
    args = parser.parse_args()

    result = upload_markdown_files(limit=args.limit)
    print(f"Vector store ID: {result.vector_store_id}")
    print(f"Files uploaded: {result.files_uploaded}")
    print(f"Chunks estimated: {result.chunks_estimated}")
    print(f"Log saved: {result.output_log}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
