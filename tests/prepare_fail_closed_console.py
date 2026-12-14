"""Print a single pasteable shell command for the restricted staging console."""

import ast
import base64
import hashlib
import zlib
from pathlib import Path


def build_probe() -> bytes:
    """Keep the original fault checks and only the invalid-citation fixture."""
    path = Path(__file__).with_name("check_demo_container_smoke.py")
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "CASES":
            node.value.elts = [
                case for case in node.value.elts if case.args[3].value == "invalid"
            ]
            if len(node.value.elts) != 1:
                raise ValueError("Expected one invalid citation case")
    tree.body = [
        node
        for node in tree.body
        if isinstance(node, (ast.ImportFrom, ast.ClassDef))
        and getattr(node, "module", "") not in {"urllib.error", "urllib.request"}
        or isinstance(node, ast.Import)
        and node.names[0].name in {"os", "json"}
        or isinstance(node, ast.Assign)
        and ast.unparse(node.targets[0])
        in {"INVALID_QUOTE", "PRIVATE_EXCEPTION", "CASES"}
        or isinstance(node, ast.FunctionDef)
        and node.name == "run_fail_closed"
    ]
    # Only invalid cases are retained, so the normal quote and abstention
    # branches of the provider fixture are unreachable.
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.If)
            and ast.unparse(node.test) == "case.status == 'abstention'"
        ):
            node.body = [ast.Pass()]
        if (
            isinstance(node, ast.IfExp)
            and ast.unparse(node.test) == "case.status == 'invalid'"
        ):
            node.test = ast.Constant(True)
            node.orelse = ast.Constant(None)
    return (ast.unparse(tree) + "\nrun_fail_closed()\n").encode()


if __name__ == "__main__":
    source = build_probe()
    digest = hashlib.sha256(source).hexdigest()
    data = base64.b64encode(zlib.compress(source, 9)).decode()
    print(
        "cd /app && /app/.venv/bin/python -u -c 'import base64,hashlib,zlib;"
        f's=zlib.decompress(base64.b64decode("{data}",validate=True));'
        f'hashlib.sha256(s).hexdigest()=="{digest}" or exit(1);'
        'print("PASS transfer SHA-256");exec(s)\''
    )
