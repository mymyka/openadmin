# SPDX-FileCopyrightText: 2026 OpenAdmin
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from fastapi import Depends, HTTPException, Request, status

from .admin_security import AdminSecurity
from .types import Permissions


def create_security_verification_dependency(security: AdminSecurity):
    def _(
        request: Request,
        permissions: Permissions = Depends(security.permissions_func),
    ) -> None:
        if request.url.path.endswith("/api/openadmin.json"):
            return

        page_id, _, component_id = request.url.path.rstrip("/").split("/")[-3:]
        ids = {page_id, component_id}

        if ids.isdisjoint(permissions.get("deny", [])) and (
            permissions.get("default") == "allow"
            or not ids.isdisjoint(permissions.get("allow", []))
        ):
            return

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to access this component",
        )

    return Depends(_)
