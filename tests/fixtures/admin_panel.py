# SPDX-FileCopyrightText: 2026 OpenAdmin
#
# SPDX-License-Identifier: AGPL-3.0-or-later

import pytest

from openadmin import fastapi


@pytest.fixture
def admin_panel():
    return fastapi.AdminPanel("Test admin panel")
