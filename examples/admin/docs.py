# SPDX-FileCopyrightText: 2026 OpenAdmin
#
# SPDX-License-Identifier: AGPL-3.0-or-later

import asyncio
import base64
import re
from statistics import mean, median

import plotly.graph_objects as go
from fastapi import Response
from fpdf import FPDF
from markdown_it import MarkdownIt
from plotly.colors import qualitative, sample_colorscale
from sqlalchemy import func, select

from openadmin import fastapi, spec

from ..lib import models
from ..lib.database import AsyncSessionDep

page = fastapi.AdminPage("Docs", icon="dock")


@page.markdown("Markdown Guide - Part 1", icon="heading", color="indigo")
def markdown_guide_part_1() -> spec.Markdown:
    return """
# Markdown Guide - Part 1: Text & Headings

This is a long-form guide that exercises most of the Markdown syntax the
*typeset* renderer supports. It is split across three components so each
one stays a manageable size.

## Headings

# Heading level 1
## Heading level 2
### Heading level 3
#### Heading level 4
##### Heading level 5
###### Heading level 6

## Emphasis

Text can be **bold**, *italic*, or ***bold and italic*** at once. Outdated
text can be ~~struck through~~, and important phrases can be
<mark>highlighted</mark> so they stand out.

Inline code looks like `const answer = 42` when you need to reference a
symbol without pulling in a full code block.

## Links

- An inline link: [OpenAdmin documentation](https://example.com/docs)
- A reference-style link: [the CommonMark spec][commonmark]
- A bare autolink: <https://example.com>

[commonmark]: https://example.com/commonmark "CommonMark Spec"

## Small print

Formulas need superscripts, like E = mc<sup>2</sup>, and subscripts, like
H<sub>2</sub>O.

The <abbr title="Hypertext Markup Language">HTML</abbr> spec defines this
as an inline element.

To save your work, press <kbd>Ctrl</kbd> + <kbd>S</kbd>.

---

Part 2 continues with lists, blockquotes, and tables.
"""


@page.markdown("Markdown Guide - Part 2", icon="list-checks", color="teal")
def markdown_guide_part_2() -> spec.Markdown:
    return """
# Markdown Guide - Part 2: Lists, Blockquotes & Tables

## Unordered lists

- First item
- Second item
  - Nested item one
  - Nested item two
- Third item

## Ordered lists

1. Preheat the oven
2. Mix the batter
3. Bake for 25 minutes
   1. Check at the 20 minute mark
   2. Rotate the pan if it browns unevenly

## Task lists

- [x] Write the first draft
- [x] Add code samples
- [ ] Proofread everything
- [ ] Ship it

## Definition lists

<dl>
<dt>Markdown</dt>
<dd>A lightweight markup language for formatting plain text.</dd>
<dt>CommonMark</dt>
<dd>A strongly defined, highly compatible specification of Markdown.</dd>
</dl>

## Blockquotes

> Simplicity is the ultimate sophistication.
>
> — Leonardo da Vinci

> Blockquotes can nest too:
>
> > Like this inner thought, which stays indented under its parent.

---

## Tables

| Feature    | Supported | Notes                       |
| :--------- | :-------: | ---------------------------: |
| Headings   |    yes    |         h1 through h6         |
| Task lists |    yes    |            GFM only           |
| Alignment  |    yes    |     left, center, and right   |

| Left | Center | Right |
| :--- | :----: | ----: |
| a    |   b    |     c |
| aa   |   bb   |    cc |

Part 3 wraps up with code blocks, media, and a disclosure.
"""


@page.markdown("Markdown Guide - Part 3", icon="code", color="violet")
def markdown_guide_part_3() -> spec.Markdown:
    return """
# Markdown Guide - Part 3: Code, Media & Extras

## Inline and block code

Reference a symbol inline with `openadmin.fastapi.AdminPage`, or drop in a
full block:

```python
def greet(name: str) -> str:
    return f"Hello, {name}!"
```

```bash
uv run fastapi dev examples/main.py --port 8000
```

```json
{
  "name": "openadmin",
  "type": "markdown"
}
```

## Images

![OpenAdmin logo](/favicon.svg)

## Disclosures

<details>
<summary>Click to expand for more detail</summary>

This content is hidden by default and only shown once the reader opts in,
which is handy for changelogs, FAQs, or anything that would otherwise
clutter the page.

</details>

---

That wraps up the three-part Markdown guide. Thanks for reading all the
way to the end!
"""


GRID_COLOR = "rgba(135,135,135,0.25)"


async def chart_image(alt: str, trace: go.Bar) -> str:
    """Render a bar trace as a PNG embedded in a markdown image."""
    figure = go.Figure(trace)
    # Transparent background and gray text stay readable in light and dark themes
    figure.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#878787", "size": 14},
        margin={"l": 0, "r": 0, "t": 0, "b": 0},
        barcornerradius=4,
    )
    figure.update_xaxes(gridcolor=GRID_COLOR, zeroline=False, automargin=True)
    figure.update_yaxes(gridcolor=GRID_COLOR, zeroline=False, automargin=True)
    if trace.orientation == "h":
        figure.update_yaxes(autorange="reversed", ticksuffix="  ", showgrid=False)
    else:
        figure.update_xaxes(showgrid=False)

    # Rendering is slow and blocking, so keep it off the event loop
    png = await asyncio.to_thread(
        figure.to_image, format="png", width=600, height=360, scale=2
    )
    return f"![{alt}](data:image/png;base64,{base64.b64encode(png).decode()})"


@page.markdown("Catalog Report", icon="chart-column", color="blue")
async def get_catalog_report(session: AsyncSessionDep) -> str:
    book_count = func.count(models.BookToGenre.book_id)
    genres = (
        await session.execute(
            select(models.Genre.name, book_count)
            .join(models.BookToGenre, models.BookToGenre.genre_id == models.Genre.id)
            .group_by(models.Genre.id, models.Genre.name)
            .order_by(book_count.desc())
            .limit(10)
        )
    ).all()

    decade = (models.Book.published_year // 10) * 10
    decades = (
        await session.execute(
            select(decade, func.count(models.Book.id))
            .where(models.Book.published_year.isnot(None))
            .group_by(decade)
            .order_by(decade)
        )
    ).all()

    genre_chart, decade_chart = await asyncio.gather(
        chart_image(
            "Bar chart of books per genre",
            go.Bar(
                x=[count for _, count in genres],
                y=[name for name, _ in genres],
                orientation="h",
                marker={"color": qualitative.Vivid[: len(genres)]},
            ),
        ),
        chart_image(
            "Bar chart of books per publication decade",
            go.Bar(
                x=[f"{year}s" for year, _ in decades],
                y=[count for _, count in decades],
                marker={
                    "color": sample_colorscale(
                        "Plasma",
                        [0.2 + 0.75 * i / len(decades) for i in range(len(decades))],
                    )
                },
            ),
        ),
    )

    all_years = await session.scalars(select(models.Book.published_year))
    years = [year for year in all_years if year is not None]
    total_books = (
        await session.execute(select(func.count(models.Book.id)))
    ).scalar_one()

    top_genre, top_count = genres[0]
    last_genre, last_count = genres[-1]
    peak_decade, peak_count = max(decades, key=lambda row: row[1])
    low_decade, low_count = min(decades, key=lambda row: row[1])

    return f"""# Catalog Report

## Summary

This report looks at **{total_books:,} books** by genre and publication year.
**{top_genre}** is the most frequent genre, and the **{peak_decade}s** are the
decade with the most books.

| Metric | Value |
| :--- | ---: |
| Books in catalog | {total_books:,} |
| Books with a publication year | {len(years):,} ({len(years) / total_books:.1%}) |
| Publication range | {min(years)}–{max(years)} |
| Median publication year | {median(years):.0f} |
| Mean books per decade | {mean(count for _, count in decades):.1f} |

## Genre distribution

{genre_chart}

*Figure 1. Ten most frequent genres. A book can belong to several genres.*

- **{top_genre}** appears on {top_count} books ({top_count / total_books:.1%} of the catalog).
- **{last_genre}**, in tenth place, appears on {last_count} books.
- The gap between first and tenth place is {top_count - last_count} books.

## Publication timeline

{decade_chart}

*Figure 2. Books per publication decade.*

- The peak is the **{peak_decade}s** with {peak_count} books.
- The lowest is the **{low_decade}s** with {low_count} books.
- The first and last decades may be only partly covered, so compare them with care.

## Method

1. Genre counts come from the book–genre links, grouped by genre.
2. Publication years are grouped into ten-year bins.
3. Books without a publication year are left out of Figure 2 and the year statistics.

> **Note:** this is generated sample data, so the patterns say nothing about real
> publishing trends.
"""


def render_pdf(*documents: str) -> bytes:
    """Turn markdown documents into one PDF, each starting on its own page."""
    parser = MarkdownIt("commonmark").enable(["table", "strikethrough"])
    pdf = FPDF()
    # The built-in fonts default to latin-1, which has no dashes or curly quotes
    pdf.core_fonts_encoding = "windows-1252"

    for document in documents:
        # Images served by the frontend can't be read here, so keep their alt text
        document = re.sub(r"!\[([^\]]*)\]\((?!data:)[^)]*\)", r"*\1*", document)
        pdf.add_page()
        # Without a width, images are drawn at their pixel size and run off the page
        width = int(pdf.epw * pdf.k)
        html = parser.render(document).replace("<img ", f'<img width="{width}" ')
        pdf.write_html(html, ul_bullet_char="•", table_line_separators=True)

    return bytes(pdf.output())


def pdf_response(filename: str, content: bytes) -> Response:
    return Response(
        content,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@page.action("Download Part 1 PDF", method="get", icon="file-down", color="indigo")
def download_part_1() -> Response:
    return pdf_response("markdown-guide-1.pdf", render_pdf(markdown_guide_part_1()))


@page.action("Download Part 2 PDF", method="get", icon="file-down", color="teal")
def download_part_2() -> Response:
    return pdf_response("markdown-guide-2.pdf", render_pdf(markdown_guide_part_2()))


@page.action("Download Part 3 PDF", method="get", icon="file-down", color="violet")
def download_part_3() -> Response:
    return pdf_response("markdown-guide-3.pdf", render_pdf(markdown_guide_part_3()))


@page.action("Download Catalog PDF", method="get", icon="file-down", color="blue")
async def download_catalog_report(session: AsyncSessionDep) -> Response:
    report = await get_catalog_report(session)
    content = await asyncio.to_thread(render_pdf, report)
    return pdf_response("catalog-report.pdf", content)


@page.action("Download Full Report", method="get", icon="files", color="green")
async def download_full_report(session: AsyncSessionDep) -> Response:
    report = await get_catalog_report(session)
    content = await asyncio.to_thread(
        render_pdf,
        markdown_guide_part_1(),
        markdown_guide_part_2(),
        markdown_guide_part_3(),
        report,
    )
    return pdf_response("full-report.pdf", content)
