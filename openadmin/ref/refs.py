# SPDX-FileCopyrightText: 2026 OpenAdmin
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Any


def reference(func: Any) -> str:
    if not hasattr(func, "__openadmin_id__"):
        raise ValueError(
            f"Object {func} doesn't have __openadmin_id__ value. It is likely not a component or admin page"
        )

    return func.__openadmin_id__  # type: ignore


def reference_all(*funcs: Any) -> list[str]:
    return [reference(func) for func in funcs]
