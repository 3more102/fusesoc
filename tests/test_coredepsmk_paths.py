# Copyright FuseSoC contributors
# SPDX-License-Identifier: BSD-2-Clause
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from fusesoc.filters.coredepsmk import Coredepsmk

MAKE=shutil.which("make")
pytestmark=pytest.mark.skipif(MAKE is None or os.name=="nt",reason="requires native POSIX GNU make")


def run_case(tmp_path, root_name, rel_source, abs_core):
    root=tmp_path/root_name
    root.mkdir()
    src=root/rel_source
    src.write_text("source")
    core=tmp_path/abs_core
    core.write_text("core descriptor")
    edam={"files":[{"name":rel_source}],"cores":{"::fixture:0":{"core_file":str(core)}}}
    assert Coredepsmk().run(edam,str(root)) is edam
    (root/"Makefile").write_text("include core-deps.mk\nartifact: $(fusesoc-deps)\n\t@touch artifact\n")
    def make(*args):
        return subprocess.run([MAKE,*args,"artifact"],cwd=root,text=True,capture_output=True)
    build=make()
    assert build.returncode==0,build.stderr
    artifact=root/"artifact"
    assert artifact.is_file()
    # Verify the actual named files are tracked, not only that Make parsed.
    os.utime(src,(1000,1000));os.utime(core,(1000,1000));os.utime(artifact,(2000,2000))
    assert make("-q").returncode==0
    os.utime(src,(3000,3000));assert make("-q").returncode==1
    os.utime(src,(1000,1000));os.utime(core,(3000,3000));assert make("-q").returncode==1


@pytest.mark.parametrize("root_name,source,core",[
    ("root","file.v","fixture.core"),
    ("root space","file.v","fixture.core"),
    ("root","source name.v","fixture name.core"),
    ("root","source#hash.v","fixture#hash.core"),
    ("root","source$dollar.v","fixture$dollar.core"),
    ("root #$","source #$.v","fixture #$.core"),
])
def test_core_dependency_include_file_tracks_literal_paths(tmp_path,root_name,source,core):
    run_case(tmp_path,root_name,source,core)
