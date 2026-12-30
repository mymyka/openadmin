# SPDX-FileCopyrightText: 2026 OpenAdmin
#
# SPDX-License-Identifier: AGPL-3.0-or-later

import pytest

from openadmin import auth
from tests.lib import auth as auth_lib


@pytest.fixture
def admin_auth():
    admin_auth = auth.AdminAuth()

    admin_auth.login()(auth_lib.login)
    admin_auth.authenticate()(auth_lib.authenticate)
    admin_auth.logout()(auth_lib.logout)
    admin_auth.profile()(auth_lib.profile)

    return admin_auth
