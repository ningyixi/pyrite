"""QA and migration agree on a version read from a real entry file."""

import json

import pytest

from pyrite.config import KBConfig
from tests._world import build_world


@pytest.mark.parametrize("scoped", [False, True], ids=["whole-kb", "single-entry"])
def test_qa_reports_the_raw_schema_version(tmp_path, scoped):
    root = tmp_path / "notes"
    root.mkdir()
    (root / "kb.yaml").write_text(
        "name: notes\ntypes:\n  note:\n    version: 2\n", encoding="utf-8"
    )
    world = build_world(tmp_path, kbs=[KBConfig(name="notes", path=root)], rest=False)
    cases = {
        "quoted": ('"2"', "'2'"),
        "fraction": ("2.9", "2.9"),
        "boolean": ("true", "True"),
        "text": ('"abc"', "'abc'"),
        "list": ("[1]", "[1]"),
        "empty-version": ("null", "None"),
        "integer": ("2", None),
        "absent": (None, None),
    }
    try:
        for entry_id, (raw, _) in cases.items():
            version = "" if raw is None else f"_schema_version: {raw}\n"
            world.add_entry(
                "notes",
                f"---\nid: {entry_id}\ntype: note\ntitle: {entry_id}\n{version}---\n\nBody.\n",
            )

        invocations = [("--entry", entry_id) for entry_id in cases] if scoped else [()]
        for args in invocations:
            result = world.cli("qa", "validate", "notes", "--format", "json", *args)
            issues = [
                issue
                for issue in json.loads(result.stdout)["issues"]
                if issue["field"] == "_schema_version"
            ]
            expected = {
                entry_id: shown
                for entry_id, (_, shown) in cases.items()
                if shown is not None and (not scoped or entry_id == args[1])
            }
            assert len(issues) == len(expected)
            assert {issue["entry_id"] for issue in issues} == set(expected)
            for issue in issues:
                assert issue["rule"] == "invalid_schema_version"
                assert issue["severity"] == "error"
                assert f"invalid _schema_version: {expected[issue['entry_id']]}" in issue["message"]
    finally:
        world.close()
