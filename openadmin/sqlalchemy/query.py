# SPDX-FileCopyrightText: 2026 OpenAdmin
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from logging import getLogger

from openadmin.fastapi import Sort
from sqlalchemy import Select, asc, desc
from sqlalchemy.orm import DeclarativeBase

logger = getLogger(__name__)


def apply_sorting(
    model: type[DeclarativeBase],
    query: Select,
    sorting: Sort[str],
) -> Select:
    for param in sorting:
        col = query.selected_columns.get(param.sort_by)

        if col is None:
            col = getattr(model, param.sort_by, None)

        if col is None:
            logger.warning(
                f"Model {model} and query doesn't have an attribute {param.sort_by} skipping..."
            )
            continue

        direction = asc if param.sort_dir == "asc" else desc

        query = query.order_by(direction(col))

    return query
