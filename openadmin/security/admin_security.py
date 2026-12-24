# SPDX-FileCopyrightText: 2026 OpenAdmin
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from collections.abc import Awaitable, Callable
from typing import Any

from .types import Permissions


class AdminSecurity:
    def __init__(self) -> None:
        self.permissions_func: Callable[[Any], Permissions | Awaitable[Permissions]] = (
            self.__create_default_profile()
        )

    def permissions(self):
        def _(
            func: Callable[..., Permissions | Awaitable[Permissions]],
        ) -> Callable:

            self.permissions_func = func

            return func

        return _

    def __create_default_profile(
        self,
    ) -> Callable[..., Permissions | Awaitable[Permissions]]:
        def _() -> Permissions:
            return {
                "default": "allow",
            }

        return _
