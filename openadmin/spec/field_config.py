# SPDX-FileCopyrightText: 2026 OpenAdmin
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Literal, NotRequired, TypedDict

from .colors import Color
from .icons import Icon

type FieldStyle = Literal["rich-text"]


class FieldConfig(TypedDict):
    reference: NotRequired[str | None]
    reference_field: NotRequired[str]
    icon: NotRequired[Icon]
    color: NotRequired[Color]
    style: NotRequired[FieldStyle]
