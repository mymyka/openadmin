# SPDX-FileCopyrightText: 2026 OpenAdmin
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from fastapi import Request

from openadmin import ref, security

from . import authors, books, overview

sec = security.AdminSecurity()


@sec.permissions()
async def permissions(req: Request) -> security.Permissions:
    workspace = req.session.get("workspace_id", "default")

    return {
        "default": "allow" if workspace == "default" else "deny",
        "allow": ref.reference_all(
            authors.page,
            books.page,
        )
        if workspace == "support"
        else ref.reference_all(
            overview.page,
        ),
    }
