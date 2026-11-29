import re
import subprocess
from pathlib import Path


source = Path("src/freedreno/ir3/ir3_array_to_ssa.c").read_text()
patch = Path(__file__).resolve().parents[1] / "ir3/0001-ir3-array-to-ssa-resolve-trivial-phi-chains.patch"

# Mesa df84ca3 expresses the same loop with the self-reference test in its condition.
upstream_loop = re.search(
    r"lookup_value\(struct ir3_register \*reg\)\s*\{\s*(?:/\*.*?\*/\s*)?"
    r"while \(reg && reg->instr->opc == OPC_META_PHI && reg->instr->data != reg\)\s*"
    r"reg = reg->instr->data;\s*return reg;\s*\}",
    source,
    re.DOTALL,
)

if upstream_loop:
    print("IR3 trivial phi chain fix already present in Mesa")
elif subprocess.run(
    ["git", "apply", "--reverse", "--check", str(patch)], capture_output=True
).returncode == 0:
    print("IR3 trivial phi chain backport already applied")
else:
    subprocess.run(["git", "apply", str(patch)], check=True)
    print("Applied IR3 trivial phi chain backport from Drivers PR #24")
