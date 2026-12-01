"""Publish four UC8 artifacts with a single durable generation pointer."""

import hashlib
import json
import os
from dataclasses import dataclass
from pathlib import Path
import re
from shutil import copyfile
from tempfile import TemporaryDirectory
from uuid import uuid4

from batch_state import sync_directory
from contracts import strict_json, validate_work_program

FILENAMES = {
    "json": "work_program.json",
    "markdown": "work_program.md",
    "excel": "work_program.xlsx",
    "log": "work_program_log.json",
}
GENERATION = re.compile(r"g-[0-9a-f]{32}")
MANIFEST = ".uc8-commit.json"


@dataclass(frozen=True)
class VerifiedPublication:
    paths: dict[str, Path]
    report: dict
    report_sha256: str


def artifact_paths(output: Path) -> dict[str, Path]:
    if output.suffix != ".json":
        raise ValueError("--output must use a .json filename")
    return {
        "json": output, "markdown": output.with_suffix(".md"), "excel": output.with_suffix(".xlsx"),
        "log": output.with_name(output.stem + "_log.json"),
    }


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sync_file(path: Path) -> None:
    path.chmod(0o600)
    with path.open("rb") as handle:
        os.fsync(handle.fileno())


class Publication:
    def __init__(self, paths: dict[str, Path]):
        self.paths = paths
        output = paths["json"]
        self.root = output.with_name(f".{output.stem}.uc8-publication")
        self.generations = self.root / "generations"
        self.current = self.root / "current"

    def alias(self, kind: str) -> Path:
        return Path(self.root.name, "current", FILENAMES[kind])

    def owns_alias(self, path: Path, kind: str) -> bool:
        return path.is_symlink() and path.readlink() == self.alias(kind)

    def validate_layout(self, inputs=()) -> Path | None:
        if any(part.endswith(".uc8-publication") for part in self.root.parent.resolve().parts):
            raise ValueError("Output artifacts cannot be placed inside a publication directory.")
        if any(source.resolve().is_relative_to(self.root.resolve()) for source in inputs):
            raise ValueError("Publication directory would overlap an input.")
        for folder in (self.root, self.generations):
            if folder.is_symlink() or (folder.exists() and not folder.is_dir()):
                raise ValueError(f"Invalid publication directory: {folder}")

        prior = self.current_generation()
        regular = [kind for kind, path in self.paths.items() if not path.is_symlink() and path.is_file()]
        if prior is None and regular and len(regular) != len(self.paths):
            raise ValueError("Partial legacy artifact set. Preserve it and choose a different output stem.")
        if prior is not None and regular:
            # A process can stop during the one-time conversion of legacy files
            # to aliases. Every unconverted file must still have the old bytes.
            manifest = self.manifest(prior)
            if not manifest["legacy"] or any(
                sha256(self.paths[kind]) != manifest["artifacts"][kind] for kind in regular
            ):
                raise ValueError("Regular artifacts disagree with the current publication.")
        return prior

    def current_generation(self) -> Path | None:
        if not self.current.is_symlink():
            if self.current.exists():
                raise ValueError("Invalid publication pointer.")
            return None
        target = self.current.readlink()
        if len(target.parts) != 2 or target.parts[0] != "generations" or not GENERATION.fullmatch(target.name):
            raise ValueError("Invalid publication pointer target.")
        generation = self.root / target
        if generation.is_symlink() or not generation.is_dir():
            raise ValueError("Publication pointer has no committed generation.")
        return generation

    def manifest(self, generation: Path) -> dict:
        metadata = generation / MANIFEST
        if metadata.is_symlink() or not metadata.is_file():
            raise ValueError("Publication commit record is missing.")
        manifest = strict_json(metadata.read_bytes())
        if (
            not isinstance(manifest, dict) or manifest.get("version") != 1
            or manifest.get("generation") != generation.name or type(manifest.get("legacy")) is not bool
            or not isinstance(manifest.get("artifacts"), dict) or manifest["artifacts"].keys() != FILENAMES.keys()
            or any(not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value)
                   for value in manifest["artifacts"].values())
        ):
            raise ValueError("Invalid publication commit record.")
        return manifest

    def verified_paths(self) -> dict[str, Path]:
        """Pin current once and verify the immutable set before returning paths."""
        return self.verified_snapshot().paths

    def verified_snapshot(self) -> VerifiedPublication:
        """Return the report parsed from the same bytes whose digest was verified."""
        generation = self.validate_layout()
        if generation is None:
            raise ValueError("No verified generation has been published.")
        metadata = self.manifest(generation)
        if metadata["legacy"]:
            raise ValueError("Legacy snapshot retained. A verified generation has not been published.")
        paths = {kind: generation / filename for kind, filename in FILENAMES.items()}
        parsed = {}
        for kind, path in paths.items():
            if path.is_symlink() or not path.is_file():
                raise ValueError(f"Publication artifact failed verification: {kind}")
            expected = metadata["artifacts"][kind]
            if kind in ("json", "log"):
                raw = path.read_bytes()
                if hashlib.sha256(raw).hexdigest() != expected:
                    raise ValueError(f"Publication artifact failed verification: {kind}")
                parsed[kind] = strict_json(raw)
            elif sha256(path) != expected:
                raise ValueError(f"Publication artifact failed verification: {kind}")
        report = parsed["json"]
        validate_work_program(report)
        if report.get("publication_generation") != generation.name or parsed["log"] != report["run_log"]:
            raise ValueError("Publication trace is inconsistent with the committed generation.")
        return VerifiedPublication(paths, report, metadata["artifacts"]["json"])

    def _stage_generation(self, write, *, legacy=False) -> Path:
        destination = self.generations / f"g-{uuid4().hex}"
        with TemporaryDirectory(prefix="stage-", dir=self.generations) as folder:
            stage = Path(folder)
            staged = {kind: stage / filename for kind, filename in FILENAMES.items()}
            write(staged, destination.name)
            digests = {}
            for kind, path in staged.items():
                sync_file(path)
                digests[kind] = sha256(path)
            commit = stage / MANIFEST
            commit.write_text(json.dumps({
                "version": 1, "generation": destination.name, "legacy": legacy, "artifacts": digests,
            }) + "\n", encoding="utf-8")
            sync_file(commit)
            sync_directory(stage)
            stage.rename(destination)
            sync_directory(self.generations)
        return destination

    def _point_to(self, generation: Path) -> None:
        temporary = self.root / f"pointer-{uuid4().hex}"
        try:
            temporary.symlink_to(generation.relative_to(self.root), target_is_directory=True)
            temporary.replace(self.current)
            sync_directory(self.root)
        finally:
            temporary.unlink(missing_ok=True)

    def _install_aliases(self) -> None:
        for kind, path in self.paths.items():
            if self.owns_alias(path, kind):
                continue
            if path.is_symlink():
                raise ValueError(f"Unexpected output symlink: {path}")
            temporary = path.with_name(f".{path.name}.uc8-alias-{uuid4().hex}")
            try:
                temporary.symlink_to(self.alias(kind))
                temporary.replace(path)
            finally:
                temporary.unlink(missing_ok=True)
        sync_directory(self.root.parent)

    def publish(self, write) -> str:
        self.validate_layout()
        if not self.root.exists():
            self.root.mkdir(mode=0o700)
            sync_directory(self.root.parent)
        if not self.generations.exists():
            self.generations.mkdir(mode=0o700)
            sync_directory(self.root)

        generation = self._stage_generation(write)
        if self.current_generation() is None and all(path.is_file() and not path.is_symlink() for path in self.paths.values()):
            def preserve_legacy(staged, _generation):
                for kind, path in self.paths.items():
                    copyfile(path, staged[kind])
            self._point_to(self._stage_generation(preserve_legacy, legacy=True))
        self._install_aliases()
        self._point_to(generation)
        return generation.name
