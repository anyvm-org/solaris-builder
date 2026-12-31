"""hooks/vm_finalize.sh: the free space of the pool is filled with zeros, and
given back although dd ends with an error."""
import subprocess
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / "hooks" / "vm_finalize.sh"

# Shell functions in place of the guest's commands: dd fails as on a full pool.
STUBS = """
zfs() { echo "zfs $*"; }
dd() { echo "dd $*"; return 1; }
sync() { echo sync; }
"""


class FinalizeZeroTest(unittest.TestCase):
    def test_fills_the_pool_and_frees_it_again(self):
        block = HOOK.read_text().split("\n# --- image size ---\n")[1]
        done = subprocess.run(["sh", "-c", STUBS + block], stdout=subprocess.PIPE,
                              universal_newlines=True, check=True)
        self.assertEqual(done.stdout.splitlines()[1:], [
            "zfs create -o compression=off -o checksum=off -o recordsize=1M rpool/zero",
            "dd if=/dev/zero of=/rpool/zero/fill bs=1024k",
            "zfs destroy -f rpool/zero",
            "sync"])


if __name__ == "__main__":
    unittest.main()
