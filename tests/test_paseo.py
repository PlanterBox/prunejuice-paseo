"""prunejuice-paseo: the `paseo-plugin-missing` machine finding (ADR-021 step 7).

No AGENTS.md section, so `assert_static` does not apply here.
"""

from __future__ import annotations

import json

import pytest

import prunejuice_paseo
from prunejuice.cli import main
from prunejuice.testing.plugins import FakeEP, catalog_text, install


def fake_paseo(tmp_path, plugins, marker=None):
    script = tmp_path / "paseo"
    pl = json.dumps(plugins)
    touch = f"echo called >> '{marker}'\n" if marker else ""
    script.write_text(f"#!/bin/sh\n{touch}cat <<'EOF'\n{pl}\nEOF\n")
    script.chmod(0o755)
    return script


@pytest.fixture
def cat(tmp_path):
    (tmp_path / "home" / "alpha").mkdir(parents=True)
    (tmp_path / "home" / "bravo").mkdir(parents=True)
    path = tmp_path / "catalog.toml"

    def write(a_plugins="[]"):
        path.write_text(catalog_text(str(tmp_path / "home"), str(tmp_path / "repo"), a_plugins=a_plugins))
        return path

    write.path = path
    return write


def codes(capsys, catalog):
    capsys.readouterr()
    main(["--catalog", str(catalog), "validate", "--json"])
    out = capsys.readouterr().out
    return [f["code"] for f in json.loads(out)]


def test_listed_and_plugin_absent_gives_the_finding(tmp_path, monkeypatch, capsys, cat):
    install(monkeypatch, FakeEP("paseo", prunejuice_paseo))
    monkeypatch.setenv("PRJ_PASEO", str(fake_paseo(tmp_path, [{"id": "other", "enabled": True}])))
    assert "paseo-plugin-missing" in codes(capsys, cat('["paseo"]'))


def test_message_and_hint_are_unchanged(tmp_path, monkeypatch, capsys, cat):
    install(monkeypatch, FakeEP("paseo", prunejuice_paseo))
    monkeypatch.setenv("PRJ_PASEO", str(fake_paseo(tmp_path, [])))
    capsys.readouterr()
    main(["--catalog", str(cat('["paseo"]')), "validate"])
    out = capsys.readouterr().out
    assert "[paseo-plugin-missing]" in out
    assert "the prunejuice plugin is absent or not enabled in Paseo" in out
    assert (
        "clone PlanterBox/paseo-plugin-prunejuice, then paseo plugin install <checkout> --id prunejuice and enable it"
        in out
    )


def test_finding_follows_the_paseo_plugin_state(tmp_path, monkeypatch, capsys, cat):
    install(monkeypatch, FakeEP("paseo", prunejuice_paseo))
    c = cat('["paseo"]')
    monkeypatch.setenv("PRJ_PASEO", str(fake_paseo(tmp_path, [{"id": "prunejuice", "enabled": False}])))
    assert "paseo-plugin-missing" in codes(capsys, c)
    monkeypatch.setenv("PRJ_PASEO", str(fake_paseo(tmp_path, [{"id": "prunejuice", "enabled": True}])))
    assert "paseo-plugin-missing" not in codes(capsys, c)


def test_unlisted_never_calls_paseo(tmp_path, monkeypatch, capsys, cat):
    install(monkeypatch, FakeEP("paseo", prunejuice_paseo))
    marker = tmp_path / "marker"
    monkeypatch.setenv("PRJ_PASEO", str(fake_paseo(tmp_path, [], marker=marker)))
    assert "paseo-plugin-missing" not in codes(capsys, cat("[]"))
    assert not marker.exists()
    assert "paseo-plugin-missing" in codes(capsys, cat('["paseo"]'))
    assert marker.exists()


@pytest.mark.parametrize("setup", ["devnull", "failing", "not-json", "not-a-list"])
def test_paseo_absent_or_unreadable_is_silent(tmp_path, monkeypatch, capsys, cat, setup):
    install(monkeypatch, FakeEP("paseo", prunejuice_paseo))
    exe = tmp_path / "paseo"
    body = {"failing": "exit 1", "not-json": "echo nope", "not-a-list": "echo '{}'"}
    if setup == "devnull":
        monkeypatch.setenv("PRJ_PASEO", "/dev/null")
    else:
        exe.write_text(f"#!/bin/sh\n{body[setup]}\n")
        exe.chmod(0o755)
        monkeypatch.setenv("PRJ_PASEO", str(exe))
    assert "paseo-plugin-missing" not in codes(capsys, cat('["paseo"]'))


def test_installed_entry_point_loads(monkeypatch, capsys, cat):
    """The real entry point (workspace install), not a fake one."""
    monkeypatch.delenv("PRJ_LOAD_PLUGINS", raising=False)
    from prunejuice import plugins

    plugins.reset()
    capsys.readouterr()
    main(["--catalog", str(cat('["paseo"]')), "plugins", "--json"])
    rows = json.loads(capsys.readouterr().out)
    row = next(r for r in rows if r["name"] == "paseo")
    assert row["distribution"] == "prunejuice-paseo"
    assert row["status"] == "loaded"
