# SPDX-FileCopyrightText: 2026 OpenAdmin
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from collections.abc import Callable
from typing import Annotated, Any, Literal, get_args

from pydantic import BaseModel, TypeAdapter, ValidationError

from fastapi import Depends, Query
from fastapi.exceptions import RequestValidationError


class PaginationParams(BaseModel):
    page: int
    per_page: int


class LoginReq(BaseModel):
    username: str
    password: str


class SortParams[K: str](BaseModel):
    sort_by: K
    sort_dir: Literal["asc", "desc"] = "asc"



class Sort[K: str](list[SortParams[K]]):

    def __class_getitem__(cls, key: Any) -> Any:
        return Annotated[list[SortParams[key]], Depends(cls._sort_dependency(key))]

    @staticmethod
    def _sort_dependency(key: Any) -> Callable[..., list[SortParams[Any]]]:
        adapter = TypeAdapter(list[SortParams[key]])
        description = (
            'JSON list of sort params, e.g. [{"sort_by": "name", "sort_dir": "desc"}]. '
            "Use [] for the default order."
        )
        if columns := get_args(key):
            description += f" Sortable columns: {', '.join(map(str, columns))}."

        def dependency(
            sort: Annotated[str, Query(description=description)] = "[]",
        ) -> list[SortParams[Any]]:
            try:
                return adapter.validate_json(sort)
            except ValidationError as exc:
                raise RequestValidationError(
                    [
                        {**error, "loc": ("query", "sort", *error["loc"])}
                        for error in exc.errors(include_url=False)
                    ]
                ) from exc

        return dependency
