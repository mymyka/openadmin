# SPDX-FileCopyrightText: 2026 OpenAdmin
#
# SPDX-License-Identifier: AGPL-3.0-or-later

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


class SortQuery:
    def __init__(self, key: Any) -> None:
        self.columns: tuple[str, ...] = get_args(key)
        self._adapter = TypeAdapter(list[SortParams[key]])  # type: ignore

    def __call__(
        self,
        sort: Annotated[
            str,
            Query(
                description=(
                    "Comma-separated columns to sort by, "
                    "prefix a column with `-` for descending, e.g. `id,-name`."
                )
            ),
        ] = "",
    ) -> list[SortParams[Any]]:
        parts = sort.split(",") if sort else []
        items = [
            {
                "sort_by": part.removeprefix("-"),
                "sort_dir": "desc" if part.startswith("-") else "asc",
            }
            for part in parts
        ]
        try:
            return self._adapter.validate_python(items)
        except ValidationError as exc:
            raise RequestValidationError(
                [
                    {**error, "loc": ("query", "sort", *error["loc"])}
                    for error in exc.errors(include_url=False)
                ]
            ) from exc


class Sort[K: str](list[SortParams[K]]):
    def __class_getitem__(_cls, key: Any) -> Any:
        return Annotated[list[SortParams[key]], Depends(SortQuery(key))]
