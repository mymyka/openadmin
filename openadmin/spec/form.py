# SPDX-FileCopyrightText: 2026 OpenAdmin
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Literal, NotRequired, TypedDict

from .colors import Color
from .field_config import FieldConfig
from .http_methods import HttpMethod
from .icons import Icon
from .json_schema import JsonSchema


class FormComponent(TypedDict):
    type: Literal["form"]
    id: str
    name: str
    description: str | None
    fields: dict[str, FieldConfig] | None
    icon: Icon | None
    color: Color | None
    method: HttpMethod
    is_hidden: bool
    form: JsonSchema | None
    body: JsonSchema | None
    query: JsonSchema | None


class FormResponse(TypedDict):
    toast: NotRequired[str]


type Form = FormResponse | None | str
