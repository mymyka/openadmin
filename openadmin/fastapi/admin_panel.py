# SPDX-FileCopyrightText: 2026 OpenAdmin
#
# SPDX-License-Identifier: AGPL-3.0-or-later


from collections.abc import Callable, Sequence
from pathlib import Path

from starlette.types import Lifespan

from fastapi import APIRouter, Depends, FastAPI, HTTPException, status
from fastapi import params as fastapi_params
from openadmin import security as admin_security
from openadmin import spec
from openadmin.auth import AdminAuth, create_authenticate_dep
from openadmin.workspaces import AdminWorkspaces

from . import exc_handler, utils
from .admin_page import AdminPage

_FRONTEND_DIR = Path(__file__).parent.parent / "__client__"


class AdminPanel:
    def __init__(
        self,
        name: str,
        *,
        description: str | None = None,
        auth: AdminAuth | None = None,
        workspaces: AdminWorkspaces | None = None,
        security: admin_security.AdminSecurity | None = None,
        lifespan: Lifespan[FastAPI] | None = None,
        dependencies: Sequence[fastapi_params.Depends] | None = None,
    ) -> None:
        self.version = "1.0.0"
        self.name = name
        self.description = description
        self.sections: list[spec.Section] = []
        self.auth = auth or AdminAuth()
        self.workspaces = workspaces
        self.security = security or admin_security.AdminSecurity()

        self.app = FastAPI(
            exception_handlers={
                HTTPException: exc_handler.http_exception_handler,
                Exception: exc_handler.app_exception_handler,
            },
            lifespan=lifespan,
            dependencies=dependencies,
        )
        self.frontend_router = APIRouter()
        self.api_router = APIRouter(
            dependencies=[
                create_authenticate_dep(self.auth.authenticate_func),
            ]
        )
        self.auth_router = APIRouter()
        self.workspaces_router = APIRouter(
            dependencies=[
                create_authenticate_dep(self.auth.authenticate_func),
            ]
        )
        self.components_router = APIRouter(
            dependencies=[
                create_authenticate_dep(self.auth.authenticate_func),
                admin_security.create_security_verification_dependency(self.security),
            ]
        )

        self.__mount_initial_routes()

    @property
    def create_spec_route(self) -> Callable[[], spec.Spec]:
        def _(
            permissions: admin_security.Permissions = Depends(
                self.security.permissions_func
            ),
        ) -> spec.Spec:
            sections = []

            for section in self.sections:
                pages = []

                for page in section["pages"]:
                    components = []

                    for component in page["components"]:
                        if component["id"] in permissions.get("deny", []):
                            continue

                        if (
                            component["id"] in permissions.get("allow", [])
                            or permissions.get("default") == "allow"
                            or page["id"] in permissions.get("allow", [])
                        ):
                            components.append(component)

                    if page["id"] in permissions.get("deny", []):
                        continue

                    if (
                        page["id"] in permissions.get("allow", [])
                        or permissions.get("default") == "allow"
                        or len(components) > 0
                    ):
                        pages.append({**page, "components": components})

                if len(pages) == 0:
                    continue

                sections.append({**section, "pages": pages})

            return {
                "id": f"{utils.get_id(self.name)}",
                "name": self.name,
                "version": self.version,
                "description": self.description,
                "sections": sections,
            }

        return _

    def section(
        self,
        name: str,
        *,
        description: str | None = None,
        icon: spec.Icon | None = None,
        pages: list[AdminPage],
    ) -> None:
        section_id = utils.get_id(name)

        self.sections.append(
            {
                "id": section_id,
                "name": name,
                "description": description,
                "icon": icon,
                "pages": [page.spec for page in pages],
            }
        )

        for page in pages:
            self.components_router.include_router(
                prefix=f"/{section_id}",
                router=page.router,
                tags=[name],
            )

    def __mount_initial_routes(self):
        self.api_router.get(
            "/openadmin.json",
            response_model=spec.Spec,
            summary="Get the OpenAdmin specification",
            description="Returns the OpenAdmin specification for this admin panel.",
        )(self.create_spec_route)

        self.frontend_router.frontend(
            "/", directory=str(_FRONTEND_DIR), fallback="index.html"
        )

        if self.auth:
            self.auth_router.post(
                "/login",
                status_code=status.HTTP_204_NO_CONTENT,
                summary="Log in",
                description="Log in user route",
            )(self.auth.login_func)
            self.auth_router.post(
                "/logout",
                status_code=status.HTTP_204_NO_CONTENT,
                summary="Log out",
                description="Log out user route",
                dependencies=[create_authenticate_dep(self.auth.authenticate_func)],
            )(self.auth.logout_func)
            self.auth_router.get(
                "/profile",
                status_code=status.HTTP_200_OK,
                summary="Get profile",
                description="Get current user profile",
                dependencies=[create_authenticate_dep(self.auth.authenticate_func)],
            )(self.auth.profile_func)

        if self.workspaces:
            self.workspaces_router.get(
                "/current",
                status_code=status.HTTP_200_OK,
                summary="Get current workspace",
                description="Get current user workspace",
            )(self.workspaces.workspace_func)

            self.workspaces_router.get(
                "",
                status_code=status.HTTP_200_OK,
                summary="Get all workspaces",
                description="Get list of user workspaces",
            )(self.workspaces.workspaces_func)

            self.workspaces_router.post(
                "",
                status_code=status.HTTP_204_NO_CONTENT,
                summary="Select workspace",
                description="Update current workspace",
            )(self.workspaces.select_workspace_func)

        self.app.include_router(
            prefix="/auth",
            router=self.auth_router,
        )
        self.app.include_router(
            prefix="/workspaces",
            router=self.workspaces_router,
        )
        self.app.include_router(
            prefix="/api",
            router=self.api_router,
        )
        self.app.include_router(
            prefix="",
            router=self.components_router,
        )
        self.app.include_router(
            self.frontend_router,
        )
