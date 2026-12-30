from types import SimpleNamespace

import pytest

from fusesoc.lockfile import LockFile, LockFileMode, load_lockfile
from fusesoc.vlnv import Vlnv


def cores(*names):
    return [SimpleNamespace(name=Vlnv(name)) for name in names]


@pytest.mark.parametrize("old,new", [
    ("v:l:a:1.0", "v:l:a:2.0"),
    ("v:l:a:1.0-r1", "v:l:a:1.0-r2"),
])
def test_update_replaces_old_version_without_duplicate_vln(tmp_path, old, new):
    p = tmp_path / "fusesoc.lock.yml"
    lock = LockFile.load(p)
    assert lock.update(cores(old, "v:l:b:1.0"))
    lock.store()
    lock = LockFile.load(p)
    assert lock.update(cores(new))
    lock.store()
    loaded = load_lockfile(p)
    assert {str(k) for k in loaded["cores"]} == {new, "v:l:b:1.0"}
    assert len(loaded["cores"]) == 2
    assert not lock.update(cores(new))
    assert lock.core_vlnv_exists(Vlnv(new))
    assert not lock.core_vlnv_exists(Vlnv(old))


def test_conflicting_new_batch_does_not_change_existing_pins(tmp_path):
    p = tmp_path / "fusesoc.lock.yml"
    lock = LockFile.load(p)
    lock.update(cores("v:l:a:1.0"))
    lock.store()
    before = p.read_bytes()
    with pytest.raises(SyntaxError, match="multiple.*versions|versions.*multiple"):
        lock.update(cores("v:l:b:1.0", "v:l:a:2.0", "v:l:a:3.0"))
    assert [str(k) for k in lock.cores_vlnv()] == ["v:l:a:1.0"]
    lock.store()
    assert p.read_bytes() == before


def test_duplicate_identical_and_distinct_vln_controls(tmp_path):
    lock = LockFile.load(tmp_path / "lock.yml")
    assert lock.update(iter(cores("v:l:a:1.0", "v:l:a:1.0", "w:l:a:1.0")))
    assert len(lock.cores()) == 2
    assert not lock.update(cores("v:l:a:1.0", "w:l:a:1.0"))
    assert set(map(str, lock.cores_vlnv())) == {"v:l:a:1.0", "w:l:a:1.0"}


def test_read_only_modes_still_do_not_update(tmp_path):
    p = tmp_path / "lock.yml"
    for mode in (LockFileMode.LOAD, LockFileMode.DISABLED):
        lock = LockFile.load(p, mode=mode)
        assert not lock.update(cores("v:l:a:1.0", "v:l:a:2.0"))
        lock.store()
        assert not p.exists()
