from __future__ import annotations

import argparse
import csv
import os
from dataclasses import dataclass
from typing import List, Optional

from pypdf import PdfReader, PdfWriter


@dataclass
class TocItem:
    level: int
    title: str
    page: int  # user-facing page number, 1-based


def read_toc_csv(csv_path: str) -> List[TocItem]:
    """
    Read TOC from CSV with columns: level,title,page.
    Supports UTF-8 / UTF-8-SIG.
    """
    items: List[TocItem] = []

    with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        required = {"level", "title", "page"}
        if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
            raise ValueError(
                f"CSV 必须包含列: {', '.join(sorted(required))}；"
                f"当前列为: {reader.fieldnames}"
            )

        for i, row in enumerate(reader, start=2):
            try:
                level = int(str(row["level"]).strip())
                title = str(row["title"]).strip()
                page = int(str(row["page"]).strip())
            except Exception as e:
                raise ValueError(f"CSV 第 {i} 行格式错误: {row}") from e

            if level < 1:
                raise ValueError(f"CSV 第 {i} 行: level 必须 >= 1")
            if not title:
                raise ValueError(f"CSV 第 {i} 行: title 不能为空")
            if page < 1:
                raise ValueError(f"CSV 第 {i} 行: page 必须 >= 1")

            items.append(TocItem(level=level, title=title, page=page))

    if not items:
        raise ValueError("目录文件为空")

    return items


def add_bookmarks(
    input_pdf: str,
    toc_items: List[TocItem],
    output_pdf: str,
    page_offset: int = 0,
) -> None:
    """
    Add bookmarks/outlines to PDF.

    page_offset:
        Real zero-based target page = toc page - 1 + page_offset
        Example:
            If visible page 1 is physical PDF page 5, page_offset = 4.
    """
    reader = PdfReader(input_pdf)
    writer = PdfWriter()

    for page in reader.pages:
        writer.add_page(page)

    total_pages = len(reader.pages)

    # parents[level - 1] stores the latest bookmark object for that level.
    parents: List[Optional[object]] = []

    for idx, item in enumerate(toc_items, start=1):
        target_page_index = item.page - 1 + page_offset

        if target_page_index < 0 or target_page_index >= total_pages:
            raise ValueError(
                f"目录第 {idx} 项页码越界: {item.title} -> 输入页码 {item.page}, "
                f"page_offset={page_offset}, 实际目标页={target_page_index + 1}, "
                f"而 PDF 总页数为 {total_pages}"
            )

        while len(parents) < item.level:
            parents.append(None)

        parents = parents[: item.level]
        parent = parents[item.level - 2] if item.level >= 2 else None

        bookmark = writer.add_outline_item(
            title=item.title,
            page_number=target_page_index,
            parent=parent,
        )

        if len(parents) == item.level:
            parents[item.level - 1] = bookmark
        else:
            parents.append(bookmark)

    with open(output_pdf, "wb") as f:
        writer.write(f)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="给 PDF 添加可跳转书签目录（Bookmarks/Outline）"
    )
    parser.add_argument("input_pdf", help="输入 PDF 路径")
    parser.add_argument("toc_csv", help="目录 CSV 路径，列为 level,title,page")
    parser.add_argument("output_pdf", help="输出 PDF 路径")
    parser.add_argument(
        "--page-offset",
        type=int,
        default=0,
        help=(
            "页码偏移量。实际目标页 = 目录页码 - 1 + page_offset。"
            "例如正文第1页实际是 PDF 第5页，则 page_offset=4"
        ),
    )

    args = parser.parse_args()

    if not os.path.exists(args.input_pdf):
        raise FileNotFoundError(f"找不到输入 PDF: {args.input_pdf}")
    if not os.path.exists(args.toc_csv):
        raise FileNotFoundError(f"找不到目录 CSV: {args.toc_csv}")

    toc_items = read_toc_csv(args.toc_csv)
    add_bookmarks(
        input_pdf=args.input_pdf,
        toc_items=toc_items,
        output_pdf=args.output_pdf,
        page_offset=args.page_offset,
    )
    print(f"已生成: {args.output_pdf}")


if __name__ == "__main__":
    main()
