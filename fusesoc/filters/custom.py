import logging
import os
import subprocess

from yaml import dump, load

try:
    from yaml import CDumper as Dumper
    from yaml import CLoader as Loader
except ImportError:
    from yaml import Dumper, Loader  # type: ignore[assignment]

logger = logging.getLogger(__name__)


class Custom:
    def run(self, edam, work_root):
        fin = "custom_filter_input.yml"
        fout = "custom_filter_output.yml"
        cmd = os.environ.get("FUSESOC_CUSTOM_FILTER")
        if not cmd:
            raise RuntimeError("Environment variable FUSESOC_CUSTOM_FILTER was not set")
        with open(os.path.join(work_root, fin), "w") as f:
            dump(edam, f, Dumper=Dumper)

        # A previous build may have left an output file behind. A successful
        # custom filter must create its own result rather than reuse that file.
        output_path = os.path.join(work_root, fout)
        try:
            os.unlink(output_path)
        except FileNotFoundError:
            pass
        subprocess.run([cmd, fin, fout], cwd=work_root, check=True)
        with open(output_path) as f:
            edam = load(f, Loader=Loader)

        return edam
