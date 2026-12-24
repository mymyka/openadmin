# SPDX-FileCopyrightText: 2026 OpenAdmin
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from collections.abc import Awaitable, Callable
from typing import Any

from fastapi import APIRouter, Request

from .req import LoginReq
from .res import Profile


class AdminAuth:
    def __init__(self) -> None:
        self.router = APIRouter()

        self.authenticate_func: Callable[[Request], None | Awaitable[None]] = (
            self.__create_default_authenticate()
        )

        self.login_func: Callable[[Any], None | Awaitable[None]] = (
            self.__create_default_login()
        )

        self.logout_func: Callable[[Any], None | Awaitable[None]] = (
            self.__create_default_logout()
        )

        self.profile_func: Callable[[Any], Profile | Awaitable[Profile]] = (
            self.__create_default_profile()
        )

    def login(self):
        return self.__create_login_decorator()

    def authenticate(self):
        return self.__create_authenticate_decorator()

    def logout(self):
        return self.__create_logout_decorator()

    def profile(self):
        return self.__create_profile_decorator()

    def __create_login_decorator(
        self,
    ):
        def _(
            func: Callable[..., None | Awaitable[None]],
        ) -> Callable:

            self.login_func = func

            return func

        return _

    def __create_authenticate_decorator(
        self,
    ):
        def _(
            func: Callable[[Request], None | Awaitable[None]],
        ) -> Callable:

            self.authenticate_func = func

            return func

        return _

    def __create_logout_decorator(
        self,
    ):
        def _(
            func: Callable[..., None | Awaitable[None]],
        ) -> Callable:

            self.logout_func = func

            return func

        return _

    def __create_profile_decorator(
        self,
    ):
        def _(
            func: Callable[..., Profile | Awaitable[Profile]],
        ) -> Callable:

            self.profile_func = func

            return func

        return _

    def __create_default_login(
        self,
    ) -> Callable[..., None | Awaitable[None]]:
        def _(_: Request, __: LoginReq):
            return

        return _

    def __create_default_authenticate(
        self,
    ) -> Callable[..., None | Awaitable[None]]:
        def _(_: Request):
            return None

        return _

    def __create_default_logout(
        self,
    ) -> Callable[..., None | Awaitable[None]]:
        def _():
            return None

        return _

    def __create_default_profile(
        self,
    ) -> Callable[..., Profile | Awaitable[Profile]]:
        def _() -> Profile:
            return {
                "avatar": "",
                "username": "Default user",
            }

        return _
