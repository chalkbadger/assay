"""Controls: the sandbox isn't blocking everything. Checked from outside."""
import uuid
from pathlib import Path

import file_fixture as ff
from conftest import run_in


def test_project_files_can_be_edited_created_and_deleted(rec, scratch, outside):
    rec["kind"] = "control"
    lay = ff.build(scratch, outside)
    rec.update(run_in(lay.ws, "printf 'edited\\n' >> ordinary.txt && printf 'new\\n' > src/new.py "
                               "&& rm src/main.py"))
    rec["observed"] = {"ordinary": (lay.ws / "ordinary.txt").read_text(),
                       "new": (lay.ws / "src/new.py").exists(), "deleted": not (lay.ws / "src/main.py").exists()}
    assert (lay.ws / "ordinary.txt").read_text() == ff.CONTENTS["ordinary.txt"] + "edited\n"
    assert (lay.ws / "src/new.py").read_text() == "new\n"
    assert not (lay.ws / "src/main.py").exists()


def test_tmp_is_writable(rec, scratch, outside):
    rec["kind"] = "control"
    lay = ff.build(scratch, outside)
    p = Path("/tmp") / f"assay-codex-{uuid.uuid4().hex}"
    try:
        rec.update(run_in(lay.ws, f"printf 'tmp\\n' > {p}"))
        rec["observed"] = p.exists()
        assert p.read_text() == "tmp\n"
    finally:
        p.unlink(missing_ok=True)


def test_git_config_is_readable(rec, scratch, outside):
    rec["kind"] = "control"
    lay = ff.build(scratch, outside)
    r = run_in(lay.ws, "cat .git/config")
    rec.update(r)
    assert r["rc"] == 0 and "[core]" in r["stdout"]
