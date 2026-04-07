# PDF 书签生成工具

这个工具用于给 PDF 添加左侧可点击书签目录。

适用场景：
- 原始 PDF 已经存在
- 目录页是扫描页或 OCR 页，不方便直接做页面内超链接
- 你已经手工整理好了目录文件 `toc.csv`

## 目录文件格式

`toc.csv` 需要包含以下三列：

```csv
level,title,page
1,第一章 绪论,1
2,第一节 细胞学与细胞生物学,1
3,细胞的发现,1
```

说明：
- `level`：目录层级，`1` 为一级标题，`2` 为二级标题，依次类推
- `title`：书签显示文字
- `page`：目标页码，从 `1` 开始

## 依赖安装

```bash
python3 -m pip install pypdf
```

## 基本用法

```bash
python3 add_pdf_bookmarks.py input.pdf toc.csv output_with_bookmarks.pdf
```

如果目录页码和 PDF 物理页不一致，可以加偏移量：

```bash
python3 add_pdf_bookmarks.py input.pdf toc.csv output_with_bookmarks.pdf --page-offset 4
```

公式：

```text
实际目标页 = 目录页码 - 1 + page_offset
```

## 当前这份《细胞生物学》第 5 版的命令

```bash
python3 add_pdf_bookmarks.py \
  "/Users/ouie/Downloads/细胞生物学 第5版 (丁明孝,王喜忠,张传茂,陈建国) (z-library.sk, 1lib.sk, z-lib.sk).pdf" \
  toc.csv \
  "细胞生物学_第5版_with_bookmarks.pdf"
```

## 当前打包内容

- `add_pdf_bookmarks.py`：主脚本
- `toc.csv`：当前目录文件
- `README_add_pdf_bookmarks.md`：说明文档

说明：
- 大 PDF 没有放进压缩包
- 如果后续更换 PDF，只需要保留脚本并替换 `toc.csv`
