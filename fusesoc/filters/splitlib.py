import logging

logger = logging.getLogger(__name__)


def flatten_vlnv(vlnv):
    return str(vlnv).lstrip(":").replace(":", "_").replace(".", "_")


class Splitlib:
    def run(self, edam, work_root):
        library_owners = {}

        def generated_name(vlnv):
            original = str(vlnv)
            name = flatten_vlnv(vlnv)
            previous = library_owners.setdefault(name, original)
            if previous != original:
                raise RuntimeError(
                    f"generated library name collision {name!r}: "
                    f"{previous!r} and {original!r}"
                )
            return name

        libdeps = {}
        for k, v in edam["dependencies"].items():
            libdeps[generated_name(k)] = [generated_name(x) for x in v]

        # Prepare generated file logical names before changing EDAM. A collision
        # must not leave a partially modified dependency or file list.
        names = [
            (f, generated_name(f["core"]))
            for f in edam["files"]
            if "logical_name" not in f
        ]
        libdeps.update(edam["flow_options"].get("library_dependencies", {}))

        edam["library_dependencies"] = libdeps
        for f, name in names:
            f["logical_name"] = name
        return edam
