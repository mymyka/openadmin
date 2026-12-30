# SPDX-FileCopyrightText: 2026 OpenAdmin
#
# SPDX-License-Identifier: AGPL-3.0-or-later

from fastapi import Request, Response

from openadmin import spec
from openadmin.fastapi import AdminPage

page = AdminPage(
    "Files",
    icon="files",
    description="Actions that download a file, by link or straight from the response",
)


def _csv_response(filename: str) -> Response:
    return Response(
        "title,author\nDune,Frank Herbert\nEmma,Jane Austen\n",
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# Stands in for wherever a real link would point, e.g. a presigned storage URL.
@page.router.get("/download/catalog.csv")
async def download_catalog() -> Response:
    return _csv_response("catalog.csv")


@page.action(
    "Get Download Link",
    method="get",
    description="Respond with a link to the file",
    icon="link",
    color="blue",
)
async def get_download_link(request: Request) -> spec.Action:
    # The download route sits next to this action, under the same page prefix.
    page_path = request.url.path.rsplit("/action/", 1)[0]
    link = request.url.replace(path=f"{page_path}/download/catalog.csv", query="")
    return {
        "toast": "Export is ready",
        "file": {
            "filename": "catalog.csv",
            "link": str(link),
        },
    }


@page.action(
    "Download File",
    method="post",
    description="Respond with the file itself",
    icon="file-down",
    color="green",
)
async def download_file() -> Response:
    return _csv_response("report.csv")
