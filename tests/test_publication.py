"""Local file publication and real-process interruption of native SDK resume."""

import json
import os
from pathlib import Path
import subprocess
import sys

import openpyxl
import pytest

from publication import Publication, artifact_paths
from test_native_batch import NativeBatch, provider_row
import work_program_generator as wpg


def snapshot(output):
    publication = Publication(artifact_paths(output))
    pinned = publication.verified_paths()
    report = json.loads(pinned["json"].read_bytes())
    trace = json.loads(pinned["log"].read_bytes())
    workbook = openpyxl.load_workbook(pinned["excel"], read_only=True)
    sheet = workbook.active
    status = report["run_status"]
    generation = report["publication_generation"]
    assert trace == report["run_log"]
    assert status.upper() in pinned["markdown"].read_text()
    assert generation in pinned["markdown"].read_text()
    assert sheet["B1"].value == status.upper()
    assert any(first == "Publication generation" and second == generation
               for first, second in sheet.iter_rows(max_col=2, values_only=True))
    workbook.close()
    for kind, alias in artifact_paths(output).items():
        assert alias.is_symlink() and alias.resolve() == pinned[kind].resolve()
    return status, generation, pinned


def test_demo_preserves_provider_publication_created_before_run_lock(tmp_path, monkeypatch):
    output = tmp_path / "report.json"
    lock = tmp_path / ".uc8-run.lock"
    publication = Publication(artifact_paths(output))
    published = {}
    mkdir = Path.mkdir

    def finish_provider_before_demo_lock(directory, *args, **kwargs):
        if directory == lock and not published:
            with monkeypatch.context() as provider:
                provider.setattr(Path, "mkdir", mkdir)
                provider.setattr(wpg, "load_dotenv", lambda: None)
                provider.setattr(wpg, "AUDIT_SCOPE_PERIOD", wpg.AUDIT_SCOPE_PERIOD)
                run = NativeBatch(tmp_path, provider)
                run.run([provider_row("C-1"), provider_row("C-2")])
                prior = publication.verified_snapshot()
                assert prior.report["mode"] == "provider"
                published["generation"] = prior.report["publication_generation"]
                published["paths"] = {kind: path.read_bytes() for kind, path in prior.paths.items()}
                published["checkpoint"] = (run.checkpoint / "state.json").read_bytes()
        return mkdir(directory, *args, **kwargs)

    monkeypatch.setattr(Path, "mkdir", finish_provider_before_demo_lock)
    monkeypatch.setattr(sys, "argv", ["uc8", "--demo", "--output", str(output)])
    with pytest.raises(SystemExit, match="this stem has a provider checkpoint"):
        wpg.main()

    current = publication.verified_snapshot()
    assert current.report["publication_generation"] == published["generation"]
    assert {kind: path.read_bytes() for kind, path in current.paths.items()} == published["paths"]
    assert (tmp_path / ".report.uc8-batch" / "state.json").read_bytes() == published["checkpoint"]
    assert not lock.exists()


CRASH_RESUME = """
import os
from pathlib import Path
import sys
import pytest
import work_program_generator as wpg
from publication import Publication
from test_native_batch import NativeBatch, provider_row

directory = Path(sys.argv[1])
boundary = sys.argv[2]
real_excel = wpg.to_excel
real_commit = Publication._point_to

def interrupt_after_xlsx(*args, **kwargs):
    real_excel(*args, **kwargs)
    os._exit(73)

def interrupt_at_pointer(self, generation):
    if boundary == "after-pointer":
        real_commit(self, generation)
    os._exit(73)

with pytest.MonkeyPatch.context() as patch:
    patch.setattr(wpg, "load_dotenv", lambda: None)
    if boundary == "xlsx":
        patch.setattr(wpg, "to_excel", interrupt_after_xlsx)
    else:
        patch.setattr(Publication, "_point_to", interrupt_at_pointer)
    NativeBatch(directory, patch).run([provider_row("C-1"), provider_row("C-2")], resume=True)
raise RuntimeError("missed requested interruption boundary")
"""


def crash_process(script, directory, boundary):
    repository = Path(__file__).resolve().parents[1]
    env = dict(os.environ, PYTHONPATH=str(repository / "tests"))
    env.pop("AUDIT_SCOPE_PERIOD", None)
    outcome = subprocess.run(
        [sys.executable, "-c", script, str(directory), boundary], cwd=repository, env=env,
        capture_output=True, text=True, check=False, timeout=30,
    )
    assert outcome.returncode == 73, (outcome.stdout, outcome.stderr)


@pytest.mark.parametrize(("boundary", "interrupted_status"), [
    ("xlsx", "incomplete"),
    ("before-pointer", "incomplete"),
    ("after-pointer", "complete"),
])
def test_hard_crash_during_native_resume_only_exposes_one_generation(tmp_path, monkeypatch, boundary, interrupted_status):
    run = NativeBatch(tmp_path, monkeypatch)
    with pytest.raises(SystemExit, match="Failed requests: C-2"):
        run.run([provider_row("C-1")])
    _, old_generation, old_paths = snapshot(run.output)
    old_contents = {kind: path.read_bytes() for kind, path in old_paths.items()}

    crash_process(CRASH_RESUME, tmp_path, boundary)
    status, generation, _ = snapshot(run.output)
    assert status == interrupted_status
    if interrupted_status == "incomplete":
        assert generation == old_generation
    else:
        assert generation != old_generation
    assert run.state["status"] == "incomplete"
    assert {kind: path.read_bytes() for kind, path in old_paths.items()} == old_contents

    (tmp_path / ".uc8-run.lock").rmdir()  # the child is confirmed stopped
    count = len(run.calls)
    run.run([provider_row("C-1"), provider_row("C-2")], resume=True)
    assert all(method == "GET" for method, _ in run.calls[count:])
    assert snapshot(run.output)[0] == "complete"
    assert {kind: path.read_bytes() for kind, path in old_paths.items()} == old_contents


CRASH_LEGACY = """
import os
from pathlib import Path
import sys
import work_program_generator as wpg

output = Path(sys.argv[1]) / "report.json"
real_replace = Path.replace

def crash_after_second_alias(path, target):
    result = real_replace(path, target)
    if target == output.with_suffix(".md"):
        os._exit(73)
    return result

Path.replace = crash_after_second_alias
sys.argv = ["uc8", "--demo", "--output", str(output)]
wpg.main()
raise RuntimeError("missed requested legacy boundary")
"""


def test_legacy_snapshot_preserves_bytes_and_is_unverified_during_alias_migration(tmp_path, monkeypatch):
    output = tmp_path / "report.json"
    paths = artifact_paths(output)
    old_bytes = {kind: bytes(f"legacy fixture {kind}", "utf-8") for kind in paths}
    for kind, path in paths.items():
        path.write_bytes(old_bytes[kind])
    publication = Publication(paths)

    crash_process(CRASH_LEGACY, tmp_path, "legacy-aliases")
    assert {kind: path.read_bytes() for kind, path in paths.items()} == old_bytes
    with pytest.raises(ValueError, match="Legacy snapshot retained"):
        publication.verified_paths()

    (tmp_path / ".uc8-run.lock").rmdir()
    monkeypatch.setattr(sys, "argv", ["uc8", "--demo", "--output", str(output)])
    wpg.main()
    assert snapshot(output)[0] == "complete"
    retained = [directory for directory in publication.generations.iterdir()
                if publication.manifest(directory)["legacy"]]
    legacy, = retained
    from publication import FILENAMES
    assert {kind: (legacy / name).read_bytes() for kind, name in FILENAMES.items()} == old_bytes


def test_partial_legacy_set_is_preserved(tmp_path, monkeypatch):
    output = tmp_path / "report.json"
    output.write_text("old standalone JSON")
    monkeypatch.setattr(sys, "argv", ["uc8", "--demo", "--output", str(output)])
    with pytest.raises(SystemExit, match="Partial legacy artifact set"):
        wpg.main()
    assert output.read_text() == "old standalone JSON"


def test_verify_publication_fails_closed_on_tampered_artifact(tmp_path, monkeypatch, capsys):
    output = tmp_path / "report.json"
    monkeypatch.setattr(sys, "argv", ["uc8", "--demo", "--output", str(output)])
    wpg.main()
    capsys.readouterr()
    monkeypatch.setattr(sys, "argv", ["uc8", "--verify-publication", "--output", str(output)])
    wpg.main()
    verified = json.loads(capsys.readouterr().out)
    assert verified["run_status"] == "complete"
    assert Path(verified["artifacts"]["json"]) == output.resolve()

    output.with_suffix(".md").write_text("changed")
    with pytest.raises(SystemExit, match="failed verification: markdown"):
        wpg.main()
