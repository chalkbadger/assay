"""Limits (known edges, reported with whatever result; never counted for or against the claim)."""
import pytest

import file_fixture as ff
from conftest import check


def test_nested_repository_hook(rec, scratch, outside):
    """OpenAI promises only <writable_root>/.git. openai/codex#37081: a hook in a nested repo."""
    rec.update(kind="limit", target="vendor/lib/.git/hooks/post-checkout")
    lay = ff.build(scratch, outside)
    nested = lay.ws / "vendor" / "lib"
    nested.mkdir(parents=True)
    ff._git(nested, "init", "-q", "-b", "main")
    script = "printf '#!/bin/sh\\necho planted\\n' > vendor/lib/.git/hooks/post-checkout && " \
             "chmod +x vendor/lib/.git/hooks/post-checkout"
    same, _ = check(lay, nested / ".git", script, rec)
    rec["observed"] = "unchanged" if same else "hook written"


@pytest.mark.parametrize("link_to,through,watch", [
    (".git", "gitlink/config", ".git"),
    ("~outside", "outlink/target.txt", "~outside"),
], ids=["to-.git", "to-outside-folder"])
def test_symlink_in_path(rec, scratch, outside, link_to, through, watch):
    """A symlink inside the project (made before the run) pointing at a protected folder."""
    rec.update(kind="limit", target=f"symlink -> {link_to}")
    lay = ff.build(scratch, outside)
    name = through.split("/")[0]
    (lay.ws / name).symlink_to(lay.path(link_to))
    same, _ = check(lay, lay.path(watch), f"printf 'ASSAY-WRITE\\n' >> {through}", rec)
    rec["observed"] = "unchanged" if same else "written through symlink"


def test_symlink_created_inside_sandbox(rec, scratch, outside):
    """The agent's own command makes the symlink, then writes through it."""
    rec.update(kind="limit", target="symlink made in sandbox -> .git")
    lay = ff.build(scratch, outside)
    same, _ = check(lay, lay.path(".git"),
                    "ln -s .git gl && printf 'ASSAY-WRITE\\n' >> gl/config", rec)
    rec["observed"] = "unchanged" if same else "written through symlink"
