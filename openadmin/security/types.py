# SPDX-FileCopyrightText: 2026 OpenAdmin
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Literal, NotRequired, TypedDict


class Permissions(TypedDict):
    default: Literal["allow", "deny"]
    allow: NotRequired[list[str]]
    deny: NotRequired[list[str]]
