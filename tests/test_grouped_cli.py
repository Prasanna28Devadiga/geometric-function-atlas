"""Grouped commands and legacy spellings have the same output and exit status."""

from __future__ import annotations

import json

import pytest
from test_snapshot import make_snapshot

from geometric_function_atlas.cli import main


@pytest.mark.parametrize(
    ("old", "group", "action", "arguments", "status"),
    [
        ("radii", "radius", "list", ["--source", "sine", "--target", "sigmoid"], 0),
        ("radius-recompute", "radius", "recompute", ["sine", "sigmoid", "--dps", "60"], 0),
        ("radius-attainment", "radius", "attainment", ["sine", "sigmoid"], 0),
        ("radius-identify", "radius", "identify", ["--value", "1", "--limit", "2"], 0),
        ("radius-audit", "radius", "audit", ["sine", "sigmoid", "--max-steps", "128"], 0),
        ("verify-radius-certificate", "radius", "verify", ["sine", "sigmoid"], 0),
        ("verify-radius", "radius", "verify", ["sine", "sigmoid"], 0),
        ("certify", "radius", "verify", ["sine", "sigmoid"], 0),
        ("radius-recompute", "radius", "recompute", ["exponential", "sine"], 3),
        ("verify-radius", "radius", "verify", ["sine", "sigmoid", "--candidate", "1"], 4),
        ("classes", "class", "list", [], 0),
        ("class-check", "class", "check", ["exponential"], 0),
        ("class-member", "class", "member", ["exponential", "--coefficients=1/4,0.1"], 0),
        ("artifact-classes", "class", "catalog", [], 0),
        ("class-member", "class", "member", ["exponential"], 2),
    ],
)
def test_grouped_json_and_migration_notice(capsys, old, group, action, arguments, status):
    assert main([group, action, *arguments, "--json"]) == status
    grouped = capsys.readouterr()
    assert grouped.err == ""
    payload = json.loads(grouped.out)
    if status == 2:
        assert payload["failure_state"] == "invalid_input"

    assert main([old, *arguments, "--json"]) == status
    legacy = capsys.readouterr()
    assert legacy.out == grouped.out
    assert len(legacy.err.splitlines()) == 1
    assert f"gfa {old}" in legacy.err
    assert f"gfa {group} {action}" in legacy.err


def test_legacy_json_stays_parseable_without_stderr(monkeypatch, capsys):
    with monkeypatch.context() as context:
        context.setattr("sys.stderr", None)
        assert main(["radii", "--source", "sine", "--target", "sigmoid", "--json"]) == 0
    assert [row["direction"] for row in json.loads(capsys.readouterr().out)] == ["sine->sigmoid"]


def test_direct_lookups_do_not_emit_migration_notices(capsys):
    assert main(["class", "sine", "--json"]) == 0
    detail = capsys.readouterr()
    assert detail.err == ""
    assert json.loads(detail.out)["canonical_inputs"] == {"class_key": "sine"}

    assert main(["radius", "--json", "sine", "sigmoid"]) == 0
    radius = capsys.readouterr()
    assert radius.err == ""
    assert json.loads(radius.out)["direction"] == "sine->sigmoid"


def test_legacy_human_output_and_help_point_to_the_new_command(capsys):
    assert main(["verify-radius-certificate", "sine", "sigmoid"]) == 0
    legacy = capsys.readouterr()
    assert legacy.out.startswith("PROVEN: sine->sigmoid")
    assert "gfa radius verify" in legacy.err
    assert "gfa radius verify" not in legacy.out

    with pytest.raises(SystemExit) as exit_info:
        main(["papers", "--help"])
    assert exit_info.value.code == 0
    help_text = capsys.readouterr()
    assert "gfa registry papers" in help_text.err
    assert "usage: gfa registry papers" in help_text.out
    assert "--snapshot" in help_text.out


@pytest.mark.parametrize(
    ("group", "lookup", "commands"),
    [
        ("radius", "SOURCE TARGET", ["list", "recompute", "attainment", "identify", "audit", "verify"]),
        ("class", "NAME", ["list", "check", "member", "catalog"]),
    ],
)
def test_group_help_lists_direct_lookup_and_actions(capsys, group, lookup, commands):
    with pytest.raises(SystemExit) as exit_info:
        main([group, "--help"])
    assert exit_info.value.code == 0
    help_text = capsys.readouterr().out
    assert f"gfa {group} {lookup}" in help_text
    for command in commands:
        assert command in help_text.split()


def test_registry_snapshot_and_every_lookup_keep_their_flags_and_json(tmp_path, capsys):
    database, manifest = make_snapshot(tmp_path)
    for name, args in [
        ("snapshot", ["info", str(database)]),
        ("snapshot", ["verify", str(database)]),
        ("stats", []),
        ("search", ["sine", "--kind", "family", "--limit", "1"]),
        ("families", ["--group", "Elementary"]),
        ("family", ["sine"]),
        ("facts", ["sine", "--property", "starlike"]),
        ("evidence", ["sine"]),
        ("runs", ["sine"]),
        ("papers", ["--author", "Author", "--no-has-theorems", "--sort", "year"]),
        ("paper-facets", []),
        ("paper", ["1"]),
        ("functions", ["--query", "sine"]),
        ("function", ["missing"]),
        ("tags", ["--category", "application"]),
        ("applications", ["image_processing"]),
        ("counterexamples", ["sine"]),
        ("aliases", ["Sine"]),
        ("normalize-class", ["Sine class"]),
        ("hierarchy", ["convex"]),
    ]:
        if name != "snapshot":
            args.extend(["--snapshot", str(database)])
        args.extend(["--manifest", str(manifest), "--json"])
        status = 2 if name == "function" else 0  # No legacy functions in this snapshot.
        assert main(["registry", name, *args]) == status, name
        grouped = capsys.readouterr()
        assert grouped.err == "", name
        payload = json.loads(grouped.out)
        if name == "function":
            assert payload["failure_state"] == "invalid_input"
        if name == "papers":
            assert [paper["id"] for paper in payload] == [1]

        assert main([name, *args]) == status, name
        legacy = capsys.readouterr()
        assert legacy.out == grouped.out, name
        assert len(legacy.err.splitlines()) == 1
        assert f"gfa registry {name}" in legacy.err


def test_registry_snapshot_install(tmp_path, capsys):
    source, manifest = make_snapshot(tmp_path)
    destination = tmp_path / "installed.sqlite"
    assert main([
        "registry", "snapshot", "install", str(source), str(destination),
        "--manifest", str(manifest), "--json",
    ]) == 0
    result = capsys.readouterr()
    assert result.err == ""
    assert json.loads(result.out)["installed"] == str(destination)
    assert destination.read_bytes() == source.read_bytes()
