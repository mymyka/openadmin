# SPDX-FileCopyrightText: 2026 OpenAdmin
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from logging import getLogger
from typing import Literal

from openadmin.fastapi import Sort
from sqlalchemy import Select, asc, desc
from sqlalchemy.orm import DeclarativeBase

logger = getLogger(__name__)


def apply_sorting(
    model: DeclarativeBase, query: Select, sorting: Sort[Literal["a"]]
) -> Select:
    for param in sorting:
        if not hasattr(model, param.sort_by):
            logger.warning(
                f"Model {model} doesn't have an atribute {param.sort_by} skipping..."
            )
            continue

        direction = asc if param.sort_dir == "asc" else desc

        query = query.order_by(direction(getattr(model, param.sort_by)))

    return query
