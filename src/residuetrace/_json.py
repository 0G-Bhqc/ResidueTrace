"""Strict JSON parsing shared by manifest auditing and claim resolution."""

import json
import math
from typing import Any

from .structure import AuditError


def loads_strict(
    text: str,
    *,
    error_cls: type[ValueError] = AuditError,
    duplicate_label: str = "JSON",
) -> Any:
    """Parse JSON while rejecting duplicate object keys and non-finite numbers."""

    def pairs_hook(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        seen: set[str] = set()
        for key, _ in pairs:
            if key in seen:
                raise error_cls(f"duplicate {duplicate_label} field {key!r}")
            seen.add(key)
        return dict(pairs)

    def finite_float(token: str) -> float:
        number = float(token)
        if not math.isfinite(number):
            raise error_cls(f"non-finite JSON number: {token}")
        return number

    def reject_constant(name: str) -> Any:
        raise error_cls(f"non-finite JSON literal: {name}")

    return json.loads(
        text,
        object_pairs_hook=pairs_hook,
        parse_float=finite_float,
        parse_constant=reject_constant,
    )
