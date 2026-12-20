# 中文版构建说明

本目录包含从 `v3_zh` 分支的中文译稿生成全书 PDF 所需的脚本。

## 目录内容

- `make_book.py`：把 `chapters/chap00.ipynb`–`chap19.ipynb` 中已经翻译好的
  markdown 单元格与代码块合并成一本完整的书稿 `think_python_zh.md`。
- `template.tex`：基于 pandoc 默认 LaTeX 模板修改，加入 xeCJK 中文字体设置。
- `header.tex`：链接颜色与代码块（fancyvrb）样式设置。

## 依赖

- Python 3
- pandoc
- TeX Live（含 `xeCJK`、`ctex` 及中文字体，例如
  `texlive-xetex texlive-lang-chinese fonts-noto-cjk`）

## 从译稿重建 PDF

在仓库根目录执行：

```bash
# 1. 合并各章译稿为单一 markdown 书稿
python3 zh_build/make_book.py think_python_zh.md

# 2. 用 pandoc + XeLaTeX 生成 PDF（book 类 / A4 / 三级中文编号）
pandoc think_python_zh.md -o think_python_3e_zh.pdf \
  --pdf-engine=xelatex \
  --template=zh_build/template.tex \
  --include-in-header=zh_build/header.tex \
  --top-level-division=chapter -N \
  --toc --toc-depth=2 -V toc-title='目录' \
  -V documentclass=book \
  -V papersize=a4 \
  -V geometry:a4paper -V geometry:margin=1in \
  -V classoption=openany \
  -V colorlinks=true \
  -V linkcolor='blue!70!black' -V toccolor='blue!70!black' \
  -V urlcolor='blue!70!black' -V citecolor='blue!70!black' -V filecolor='blue!70!black' \
  -V CJKmainfont='Noto Serif CJK SC' \
  -V CJKsansfont='Noto Sans CJK SC' \
  -V CJKmonofont='JetBrains Mono' \
  -V fontsize=10pt
```

## 翻译范围

- `chapters/chap00.ipynb`–`chap19.ipynb`：翻译全部 markdown 单元格，
  保留代码块、行内代码、链接 URL 与 Markdown 结构。
- `jb/index.md`、`jb/blank.md`、`jb/quizzes.md`：辅助文档已译为中文。
- `jb/_config.yml`：加入中文 LaTeX 字体配置与中文书名。

代码单元格（code cells）保持原样，未作翻译。

## 版式、章节编号与页码规则

- LaTeX 文档类为 `book`，A4 版式（`-V documentclass=book -V papersize=a4 -V geometry:a4paper`）。
- 封面单独成页，位于目录之前，书名为「Think Python: 像计算机科学家一样思考」；
  封面后为不编号的独立版权页；封面、版权页、目录页均不显示页码。
- 目录标题为「目录」，目录收录到二级标题（`--toc-depth=2`），目录之后前言另起新页。
- 每章由 `\chapter` 起排，`book` 类自动另起一页，不与前一章尾页同页。
  通过 `openany` 与 `\let\cleardoublepage\clearpage` 不生成奇偶空白页。
- 第 2 章及其后各章末尾的购买/支持/新书推荐段落不在 PDF 书稿中排印，
  但源 notebook 中原文完整保留（由 `make_book.py` 在生成书稿时剔除）。
- 第 2 章起，每章以该章「练习」段落文字结束：练习之后的解答占位代码
  （`# Solution goes here`）、测试代码，以及排在下一章标题前、排版时会落到
  上一章末尾的环境初始化代码（`from os.path import basename … import thinkpython`）
  均不进入 PDF 书稿；源 notebook 中原文完整保留。第 1 章「欢迎」不在剔除范围内。
- 章节编号符合中文纸质科技书规范（`titlesec` + `titletoc`）：
  - 一级：`第x章 该章标题`
  - 二级：`x.m 该章第m小节标题`
  - 三级：`x.m.n 该章第m小节第n小小节标题`
  - 前言为不编号章节（`{.unnumbered}` → `\chapter*`），不占用章号。
- 封面之后、第一章之前（目录与前言）：`\frontmatter` 小写罗马页码，从 `i` 开始。
- 第一章正文起：`\mainmatter` 阿拉伯页码，从 `1` 开始（符合一般纸质书的出版惯例）。

上述页码切换由 `template.tex`（封面后 `\frontmatter`）与
`make_book.py`（第一章前 `\mainmatter`）共同实现。

## 页眉页脚

- 遵循纸质科技书惯例：偶数页（verso）页眉为当前章节标题「第x章 章标题」，
  奇数页（recto）页眉为当前小节标题「x.m 小节标题」。
- 章、节标记在 `\AtBeginDocument` 阶段重定义，避免被 hyperref/bookmark
  重置为英文 `Chapter N.` 格式；页眉不含水平分割线。
- 页脚页码在奇偶页外缘左右对称（偶数页左、奇数页右）。

## 超链接颜色

- 正文中的超链接与目录条目标签统一显示为蓝色高亮（`blue!70!black`），
  由构建命令中的 `-V colorlinks -V linkcolor -V toccolor -V urlcolor -V citecolor`
  变量控制（在模板 preamble 的 `\hypersetup` 中生效）。
- 代码块由 fancyvrb 的 `Verbatim` 环境渲染，其中的 URL 不会被解析为超链接，
  因此保持等宽原色，不受链接颜色影响。
