"""Private local checkpoint for a single billed submission and its verified receipts."""

import json
import os
import re
from pathlib import Path
from tempfile import NamedTemporaryFile

from contracts import strict_json


def _sync_directory(directory: Path) -> None:
    descriptor = os.open(directory, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _write_private_json(path: Path, data: dict) -> None:
    temporary = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as handle:
            temporary = Path(handle.name)
            json.dump(data, handle, ensure_ascii=False, allow_nan=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        temporary.replace(path)
        _sync_directory(path.parent)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


class BatchCheckpoint:
    def __init__(self, directory: Path, *, resume: bool):
        self.directory = directory
        self.resume = resume
        self.state = None

    def prepare(self, request_signature: str, input_provenance: dict) -> None:
        state_path = self.directory / "state.json"
        if self.resume:
            if state_path.is_symlink() or not state_path.is_file():
                raise ValueError(f"No persisted batch at {state_path}; resume cannot submit a new batch.")
            state = strict_json(state_path.read_text(encoding="utf-8"))
            if (
                not isinstance(state, dict) or state.get("version") != 1
                or not isinstance(state.get("attempts"), list)
                or state.get("status") not in ("submission_pending", "submission_unknown", "submitted", "incomplete", "complete")
            ):
                raise ValueError("Invalid or unsupported batch checkpoint.")
            if state.get("request_signature") != request_signature or state.get("input_provenance") != input_provenance:
                raise ValueError(f"Inputs, scope or request contract differ from the checkpoint at {state_path}.")
            if not valid_batch_id(state.get("batch_id")):
                raise ValueError(f"Submission outcome is unknown at {state_path}. Reconcile it with the provider before any new run.")
            if state.get("status") == "complete":
                raise ValueError(f"The provider checkpoint at {state_path} already has a complete report.")
            self.state = state
            return

        try:
            self.directory.mkdir(mode=0o700)
        except FileExistsError as exc:
            raise ValueError(
                f"A prior submission checkpoint exists at {self.directory}. Use --resume for its known batch."
            ) from exc
        _sync_directory(self.directory.parent)
        self.state = {
            "version": 1, "request_signature": request_signature, "input_provenance": input_provenance,
            "batch_id": None, "status": "submission_pending", "attempts": [],
        }
        _write_private_json(state_path, self.state)

    @property
    def batch_id(self):
        return self.state["batch_id"]

    def bind(self, batch_id: str) -> None:
        self.state.update(batch_id=batch_id, status="submitted")
        _write_private_json(self.directory / "state.json", self.state)

    def finish(self, report: dict) -> None:
        if self.state is not None:
            status = report["run_status"]
            self.state["status"] = status if self.batch_id else "submission_unknown"
            self.state["attempts"].append({
                "status": status,
                "failed_request_ids": report["failed_request_ids"],
                "batch_issues": report["batch_issues"],
            })
            _write_private_json(self.directory / "state.json", self.state)

    def read_receipts(self, request_ids: set[str]) -> dict[str, dict]:
        retained = {}
        if self.resume:
            for request_id in request_ids:
                path = self.directory / f"{request_id}.jsonl-row"
                if path.is_symlink():
                    raise ValueError(f"Unsafe symlink in batch receipts: {path.name}")
                if path.is_file():
                    receipt = strict_json(path.read_text(encoding="utf-8"))
                    if (
                        not isinstance(receipt, dict) or receipt.get("custom_id") != request_id
                        or receipt.get("status") != "succeeded" or not isinstance(receipt.get("raw_response"), str)
                        or any(type(receipt.get(key)) is not int or receipt[key] < 0 for key in ("input_tokens", "output_tokens"))
                    ):
                        raise ValueError(f"Invalid verified batch receipt: {path.name}")
                    if not receipt.get("invalidated"):
                        retained[request_id] = receipt
        return retained

    def save_receipt(self, response_entry: dict) -> None:
        _write_private_json(self.directory / f"{response_entry['custom_id']}.jsonl-row", response_entry)

    def invalidate_receipt(self, request_id: str) -> None:
        path = self.directory / f"{request_id}.jsonl-row"
        if path.is_file() and not path.is_symlink():
            receipt = strict_json(path.read_text(encoding="utf-8"))
            receipt["invalidated"] = True
            _write_private_json(path, receipt)


def valid_batch_id(batch_id) -> bool:
    return isinstance(batch_id, str) and re.fullmatch(r"[A-Za-z0-9_-]+", batch_id) is not None
