from __future__ import annotations

import hashlib


def derive_instance_seed(benchmark_seed: int, instance_id: str, namespace: str) -> int:
    digest = hashlib.sha256(f"{benchmark_seed}:{instance_id}:{namespace}".encode("ascii")).digest()
    return int.from_bytes(digest[:4], byteorder="big", signed=False)


def entry_symbol(instance_id: str) -> str:
    return f"run_{instance_id}_once"


def epilogue_symbol(instance_id: str) -> str:
    return f"bc_{instance_id}_epilogue"

