#!/usr/bin/env python3
"""Regenerate gRPC stubs from aether.proto.

Run from the project root:
    python core/grpc_gen/_generate.py
"""
import subprocess, sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent.parent
proto = root / "proto" / "aether.proto"
out = root / "core" / "grpc_gen"

cmd = [
    sys.executable, "-m", "grpc_tools.protoc",
    f"-I={root / 'proto'}",
    f"--python_out={out}",
    f"--grpc_python_out={out}",
    str(proto),
]
print("Running:", " ".join(cmd))
subprocess.check_call(cmd)
print("Done. Stubs written to", out)
