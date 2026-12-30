"""Custom filters must produce a fresh successful EDAM result."""
import stat

import pytest

from fusesoc.filters.custom import Custom


def command(tmp_path, monkeypatch, actions):
    script = tmp_path / "filter"
    script.write_text("#!/usr/bin/env python3\n" + actions)
    script.chmod(script.stat().st_mode | stat.S_IXUSR)
    monkeypatch.setenv("FUSESOC_CUSTOM_FILTER", str(script))


def test_failed_filter_does_not_load_stale_output(tmp_path, monkeypatch):
    command(tmp_path, monkeypatch, "raise SystemExit(8)\n")
    output = tmp_path / "custom_filter_output.yml"
    output.write_text("name: stale\n")
    with pytest.raises(Exception, match="8"):
        Custom().run({"name": "fresh"}, tmp_path)


def test_success_without_output_does_not_load_stale_output(tmp_path, monkeypatch):
    command(tmp_path, monkeypatch, "pass\n")
    (tmp_path / "custom_filter_output.yml").write_text("name: stale\n")
    with pytest.raises(FileNotFoundError):
        Custom().run({"name": "fresh"}, tmp_path)


def test_nonzero_filter_with_output_still_fails(tmp_path, monkeypatch):
    command(tmp_path, monkeypatch, "import sys\nopen(sys.argv[2], 'w').write('name: failed\\n')\nraise SystemExit(9)\n")
    with pytest.raises(Exception, match="9"):
        Custom().run({"name": "fresh"}, tmp_path)


def test_success_replaces_old_output(tmp_path, monkeypatch):
    command(tmp_path, monkeypatch, "import sys\nopen(sys.argv[2], 'w').write(open(sys.argv[1]).read())\n")
    (tmp_path / "custom_filter_output.yml").write_text("name: stale\n")
    result = Custom().run({"name": "fresh", "files": [{"name": "top.v"}]}, tmp_path)
    assert result == {"name": "fresh", "files": [{"name": "top.v"}]}


def test_unconfigured_filter_is_explicit_error(tmp_path, monkeypatch):
    monkeypatch.delenv("FUSESOC_CUSTOM_FILTER", raising=False)
    with pytest.raises(RuntimeError, match="FUSESOC_CUSTOM_FILTER"):
        Custom().run({"name": "fresh"}, tmp_path)
