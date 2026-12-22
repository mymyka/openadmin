# SPDX-FileCopyrightText: 2026 OpenAdmin
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from fastapi import Request

from openadmin import ref, security

from . import authors, books

sec = security.AdminSecurity()


@sec.permissions()
async def permissions(req: Request) -> security.Permissions:
    return {
        "default": "deny",
        "allow": ref.reference_all(books.get_all_books, authors.page),
    }
