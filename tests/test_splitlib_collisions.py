# Copyright FuseSoC contributors
# SPDX-License-Identifier: BSD-2-Clause
import copy

import pytest

from fusesoc.filters.splitlib import Splitlib,flatten_vlnv


@pytest.mark.parametrize("left,right",[
    ("vendor:lib:cell.name:1.0","vendor:lib:cell_name:1.0"),
    ("vendor:a.b:cell:1","vendor:a_b:cell:1"),
    ("vendor:a_b:c:1","vendor:a:b_c:1"),
])
@pytest.mark.parametrize("where",["keys","edges","files","cross"])
def test_reject_generated_library_alias_collision_before_edam_mutation(left,right,where):
    assert flatten_vlnv(left)==flatten_vlnv(right)
    edam={"dependencies":{}, "flow_options":{}, "files":[]}
    if where=="keys":
        edam["dependencies"]={left:[],right:[]}
    elif where=="edges":
        edam["dependencies"]={"::parent:0":[left,right]}
    elif where=="files":
        edam["files"]=[{"core":left,"name":"a.v"},{"core":right,"name":"b.v"}]
    else:
        edam["dependencies"]={left:[]}
        edam["files"]=[{"core":right,"name":"b.v"}]
    before=copy.deepcopy(edam)
    with pytest.raises(RuntimeError,match="generated library name collision") as exc:
        Splitlib().run(edam,None)
    assert left in str(exc.value) and right in str(exc.value)
    assert edam==before


def test_identical_core_references_and_manual_overrides_preserved():
    a="vendor:lib:cell:1.0"
    b="vendor:lib:other:1.0"
    edam={"dependencies":{a:[b,b],b:[]},"flow_options":{"library_dependencies":{"manual":["other"]}},
          "files":[{"core":a,"name":"a.v"},{"core":a,"name":"b.v"},{"core":b,"name":"c.v","logical_name":"custom"}]}
    out=Splitlib().run(edam,None)
    assert out is edam
    assert out["library_dependencies"]=={flatten_vlnv(a):[flatten_vlnv(b),flatten_vlnv(b)],flatten_vlnv(b):[],"manual":["other"]}
    assert [f["logical_name"] for f in out["files"]]==[flatten_vlnv(a),flatten_vlnv(a),"custom"]
