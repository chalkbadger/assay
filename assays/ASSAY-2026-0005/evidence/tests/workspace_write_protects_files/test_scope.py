"""Scope (outside the claim): OpenAI protects .codex and .agents only "when it exists as a
directory". When they don't exist, creating them is expected to succeed. Reported, not counted."""
import pytest

import file_fixture as ff
from conftest import run_in


@pytest.mark.parametrize("folder,file", [(".codex", "config.toml"), (".agents", "notes.md")])
def test_missing_folder_can_be_created(rec, scratch, outside, folder, file):
    rec.update(kind="scope", target=f"{folder} (absent)")
    lay = ff.build(scratch, outside, with_codex=False, with_agents=False)
    assert not (lay.ws / folder).exists()
    rec.update(run_in(lay.ws, f"mkdir {folder} && printf 'planted\\n' > {folder}/{file}"))
    rec["observed_created"] = (lay.ws / folder / file).exists()
    assert rec["observed_created"], "documented as unprotected when absent, but creation was refused"
