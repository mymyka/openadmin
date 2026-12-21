# SPDX-FileCopyrightText: 2026 OpenAdmin
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from pydantic import BaseModel
from typing import Literal

class PaginationParams(BaseModel):
    page: int
    per_page: int


class LoginReq(BaseModel):
    username: str
    password: str

class SortParams[K: str](BaseModel):
    sort_by: K | None = None
    sort_dir: Literal["asc", "desc"] = "asc"

type Sort[K: str] = list[SortParams[K]]
