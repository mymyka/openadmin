# SPDX-FileCopyrightText: 2026 OpenAdmin
#
# SPDX-License-Identifier: AGPL-3.0-or-later

import pytest
from fastapi import FastAPI


@pytest.fixture
def app():
    return FastAPI()
