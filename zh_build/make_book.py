#!/usr/bin/env python3
"""把翻译后的 Jupyter notebook 合并成一本完整的 markdown 书稿，供 pandoc 生成 PDF。"""
import json, os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, "think_python_zh.md")

# 图片远程 URL -> 本地文件名
IMG_MAP = {
    "https://github.com/AllenDowney/ThinkPython/raw/v3/jupyturtle_pie.png": "jupyturtle_pie.png",
    "https://github.com/AllenDowney/ThinkPython/raw/v3/jupyturtle_flower.png": "jupyturtle_flower.png",
}

def clean_images(s):
    for url, local in IMG_MAP.items():
        s = s.replace(url, local)
    return s

# 每章结尾的版权声明段落（源 notebook 中保留不动，仅在生成书稿时剔除）
COPYRIGHT_RE = re.compile(
    r'^\[Think Python(?:\s*[：:]?\s*(?:第\s*3\s*版|3rd Edition))?\]'
    r'\(https://allendowney\.github\.io/ThinkPython/index\.html\)'
)

def is_copyright_cell(text):
    """判断 markdown cell 是否为章末版权声明段落。"""
    return bool(COPYRIGHT_RE.match(text.strip()))

# 章末推广段落：Bookshop.org / Amazon 购买链接、支持 Green Tea Press、推荐新书。
# 仅在第 2 章及其后各章的书稿中剔除；源 notebook 中原文保持不变。
PROMO_RE = re.compile(r'^你可以从\s*\[Bookshop\.org\]')

def is_promo_cell(text):
    """判断 markdown cell 是否为章末购买/支持/新书推荐段落。"""
    return bool(PROMO_RE.match(text.strip()))

# 练习标题（"## 练习" / "### 练习" 等）
EXERCISE_RE = re.compile(r'^#{1,4}\s*练习')
# 章首环境初始化代码：from os.path import basename, exists ... import thinkpython
# 该 cell 排在章标题之前，排版时会被挤到上一章末尾，使上一章看起来"练习后还有代码"
SETUP_RE = re.compile(r'^from\s+os\.path\s+import\s+basename')
# 解答占位代码单元格
SOLUTION_RE = re.compile(r'^#\s*Solution goes here\s*$')

def nb_to_md(path, drop_promo=False, drop_setup=False, drop_trailing_code=False):
    nb = json.load(open(path, encoding="utf-8"))
    cells = nb["cells"]

    # 定位最后一个"练习"标题 cell：从第 2 章起，书稿到练习文字结束即为章末，
    # 其后所有非空 code cell（解答占位、测试代码等）均不进入书稿。
    last_exercise = None
    if drop_trailing_code:
        for j, c in enumerate(cells):
            if c["cell_type"] == "markdown":
                s = c.get("source", [])
                t = "".join(s) if isinstance(s, list) else s
                if EXERCISE_RE.match(t.strip()):
                    last_exercise = j

    parts = []
    for j, cell in enumerate(cells):
        src = cell.get("source", [])
        if isinstance(src, list):
            text = "".join(src)
        else:
            text = src
        if cell["cell_type"] == "code":
            stripped = text.strip()
            # 剔除章首 setup 代码（排在章标题之前，排版时会落到上一章末尾）。
            # 仅对书第 2 章及以后的章首生效；chap01 的 setup 位于第1章"欢迎"内，
            # 不在章末，故保留。
            if drop_setup and SETUP_RE.match(stripped):
                continue
            if drop_trailing_code:
                # 剔除解答占位代码
                if SOLUTION_RE.match(stripped):
                    continue
                # 剔除最后一个练习标题之后的所有非空代码 cell
                if last_exercise is not None and j > last_exercise:
                    continue
        if cell["cell_type"] == "markdown":
            # 章末版权段落统一放到封面后的独立版权页，正文书稿中剔除
            if is_copyright_cell(text):
                continue
            # 第 2 章起的后续章节，剔除章末推广段落（源文件保留）
            if drop_promo and is_promo_cell(text):
                continue
            text = clean_images(text)
            if not text.endswith("\n"):
                text += "\n"
            parts.append(text)
        elif cell["cell_type"] == "code":
            # 去掉纯空代码单元格
            if not text.strip():
                continue
            # 去掉 Jupyter 魔术命令 %%expect 等首行的注释性标记保留
            parts.append("~~~~python\n" + text.rstrip("\n") + "\n~~~~\n")
    return "\n".join(parts)

def main():
    chapters = ["chap00"] + [f"chap{i:02d}" for i in range(1, 20)]
    book = []
    # 封面由 LaTeX 模板（zh_build/template.tex）生成，置于目录之前；
    # 此处不再插入封面文字，避免重复出现并进入目录。
    for idx, ch in enumerate(chapters):
        path = os.path.join(REPO, "chapters", ch + ".ipynb")
        # chapters[0]=前言；chap01 文件含书第1章"欢迎"与第2章"作为一种思维方式的编程"
        # chapters[2:]=书第3章及以后。
        # - 推广段落：书第3章起剔除（idx>=2）
        # - 章首 setup 代码：书第3章起剔除（idx>=2），其排版会落到上一章末尾
        # - 练习结束后的代码：书第2章起剔除（idx>=1，含 chap01 内第2章）
        md = nb_to_md(path, drop_promo=(idx >= 2),
                      drop_setup=(idx >= 2),
                      drop_trailing_code=(idx >= 1))
        if ch == "chap00":
            # 前言不参与章节编号（book 类 \chapter*），但仍进入目录
            md = re.sub(r'^# 前言\s*$', '# 前言 {.unnumbered}', md, count=1, flags=re.M)
            # 前言下的小节同样不编号，避免目录出现「0.1」这类编号
            md = re.sub(r'^(## .+?)\s*$', r'\1 {.unnumbered}', md, flags=re.M)
            # \chapter* 不会更新页眉，手动设置前言页眉，避免沿用「目录」；
            # 同时在前言标题之后才启用带页码的 fancy 样式，使封面/版权/目录均不编号
            md = md.replace('# 前言 {.unnumbered}',
                            '# 前言 {.unnumbered}\n\n\\pagestyle{fancy}\n\\markboth{前言}{前言}', 1)
            # 原 notebook 中订购说明等段落排在标题之前；将标题提到最前，
            # 使 \chapter* 另起新页时这些段落随前言正文同页呈现
            lines = md.split("\n")
            for i, line in enumerate(lines):
                if line.strip() == "# 前言 {.unnumbered}":
                    lines.insert(0, lines.pop(i))
                    break
            md = "\n".join(lines)
        if ch == "chap01":
            # 第一章正文起：\mainmatter 重置章编号并切换为阿拉伯页码，从 1 开始
            book.append("\\mainmatter\n")
            # 原 notebook 在章标题前有订购说明等段落；将首个一级标题提到最前，
            # 使 \mainmatter 后紧跟 \chapter，第一章页码确实从 1 起排
            lines = md.split("\n")
            for i, line in enumerate(lines):
                if line.startswith("# "):
                    lines.insert(0, lines.pop(i))
                    break
            md = "\n".join(lines)
        book.append(md)
        # book 类的 \chapter 本身会另起一页，无需在每章后插入 \newpage
    # 附录：辅助文档（如果存在）
    for extra in ["jb/blank.md", "jb/quizzes.md"]:
        p = os.path.join(REPO, extra)
        if os.path.exists(p):
            book.append("\n\\newpage\n")
            book.append(open(p, encoding="utf-8").read())
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(book))
    print("written", OUT, os.path.getsize(OUT), "bytes")

if __name__ == "__main__":
    main()
