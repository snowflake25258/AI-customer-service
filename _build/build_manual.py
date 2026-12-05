"""组装完整手册：Markdown → DOCX（带封面、分页、页码），输出到桌面文件夹。"""

import re
import shutil
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(r"D:\uv-homework")
BUILD = ROOT / "_build"
DESKTOP = Path(r"D:\Zhuomian")
OUT_DIR = DESKTOP / "AI客服Agent-交付资料"
OUT_DIR.mkdir(parents=True, exist_ok=True)

PARTS = [
    ("第一部分　API 连接指南（从零到跑通）", BUILD / "01-api.md"),
    ("第二部分　部署与运行（一步一步照做）", BUILD / "02-deploy.md"),
    ("第三部分　项目介绍", ROOT / "docs" / "01-项目介绍.md"),
    ("第四部分　知识点总览", ROOT / "docs" / "03-知识点总览.md"),
    ("第五部分　面试问题与参考答案", ROOT / "docs" / "05-面试问题与答案.md"),
    ("第六部分　简历怎么写（个人项目版 + 公司项目组版）", BUILD / "06-resume.md"),
    ("第七部分　附录（命令 / 文件 / 报错 / 术语）", BUILD / "07-appendix.md"),
]

doc = Document()

# ---------- 全局样式 ----------
normal = doc.styles["Normal"]
normal.font.name = "微软雅黑"
normal.font.size = Pt(10.5)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
normal.paragraph_format.line_spacing = 1.35
normal.paragraph_format.space_after = Pt(4)

for name, size, color in [
    ("Heading 1", 17, RGBColor(0x1A, 0x36, 0x5D)),
    ("Heading 2", 13.5, RGBColor(0x1A, 0x36, 0x5D)),
    ("Heading 3", 11.5, RGBColor(0x33, 0x33, 0x33)),
]:
    st = doc.styles[name]
    st.font.name = "微软雅黑"
    st.font.size = Pt(size)
    st.font.color.rgb = color
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    st.paragraph_format.space_before = Pt(10 if name == "Heading 1" else 8)
    st.paragraph_format.space_after = Pt(6)

# 页边距
for section in doc.sections:
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.4)
    section.right_margin = Cm(2.2)


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run._r.addnext(fld)
    r = p.add_run("  /  ")
    r.font.size = Pt(9)
    fld2 = OxmlElement("w:fldSimple")
    fld2.set(qn("w:instr"), "NUMPAGES")
    r._r.addnext(fld2)


add_page_number_footer(doc.sections[0])


def add_code(text: str):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Pt(10)
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.1
    run = p.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(0x2D, 0x2D, 0x2D)
    # 浅灰背景
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), "F4F5F7")
    pPr.append(shd)


def add_table(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    if len(cells) < 2:
        return
    header = cells[0]
    body = [r for r in cells[1:] if not re.fullmatch(r"[\s|:\-]+", "|".join(r))]
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Light Grid Accent 1"
    t.autofit = True
    for i, h in enumerate(header):
        cell = t.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(clean(h))
        run.bold = True
        run.font.size = Pt(9.5)
    for r in body:
        row = t.add_row()
        for i in range(len(header)):
            cell = row.cells[i]
            cell.text = ""
            run = cell.paragraphs[0].add_run(clean(r[i]) if i < len(r) else "")
            run.font.size = Pt(9)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def clean(text: str) -> str:
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"`(.+?)`", r"\1", text)
    text = re.sub(r"\[(.+?)\]\((.+?)\)", r"\1（\2）", text)
    return text


def convert(md_path: Path):
    lines = md_path.read_text(encoding="utf-8").splitlines()
    i, first_h1 = 0, True
    while i < len(lines):
        line = lines[i]
        s = line.strip()

        if s.startswith("```"):
            i += 1
            buf = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            add_code("\n".join(buf))
            i += 1
            continue

        if s.startswith("|") and i + 1 < len(lines) and set(lines[i + 1].strip()) <= set("|-: "):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i])
                i += 1
            add_table(rows)
            continue

        m = re.match(r"^(#{1,6})\s+(.*)$", s)
        if m:
            level, text = len(m.group(1)), clean(m.group(2))
            if level == 1:
                if first_h1:
                    first_h1 = False   # 文档内首个 H1 由外层（部分标题）渲染
                    i += 1
                    continue
                doc.add_heading(text, level=2)
            else:
                doc.add_heading(text, level=min(level, 4))
            i += 1
            continue

        if s.startswith(">"):
            p = doc.add_paragraph(clean(s.lstrip("> ").strip()))
            p.paragraph_format.left_indent = Pt(12)
            for r in p.runs:
                r.italic = True
                r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
            i += 1
            continue

        if re.fullmatch(r"-{3,}", s):
            i += 1
            continue

        m = re.match(r"^\s*[-*]\s+(.*)$", line)
        if m:
            doc.add_paragraph(clean(m.group(1)), style="List Bullet")
            i += 1
            continue

        m = re.match(r"^\s*\d+\.\s+(.*)$", line)
        if m:
            doc.add_paragraph(clean(m.group(1)), style="List Number")
            i += 1
            continue

        if not s:
            i += 1
            continue

        p = doc.add_paragraph(clean(s))
        p.paragraph_format.space_after = Pt(4)
        i += 1


# ---------- 封面 ----------
for _ in range(3):
    doc.add_paragraph()

t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("智能客服 Agent 全栈工程")
r.font.size = Pt(30)
r.bold = True
r.font.color.rgb = RGBColor(0x1A, 0x36, 0x5D)
r.font.name = "微软雅黑"
r._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")

st = doc.add_paragraph()
st.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = st.add_run("完整手册 · API 连接 / 部署运行 / 知识点 / 面试 / 简历")
r.font.size = Pt(14)
r.font.color.rgb = RGBColor(0x44, 0x44, 0x44)
r.font.name = "微软雅黑"
r._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")

doc.add_paragraph()
meta = doc.add_paragraph()
meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = meta.add_run("LangChain 1.5 · LangGraph · FastAPI · RAG · Human-in-the-loop")
r.font.size = Pt(11)
r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

for _ in range(6):
    doc.add_paragraph()

info = doc.add_paragraph()
info.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = info.add_run("2025 年 12 月　|　Windows 11 · Python 3.13.18 · uv 0.13.8")
r.font.size = Pt(10.5)
r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

doc.add_page_break()

# ---------- 前言 / 使用说明（cover md 的正文） ----------
cover = (BUILD / "00-cover.md").read_text(encoding="utf-8").splitlines()
# 跳过前 4 行（标题与副标题已在封面渲染）
body_start = 0
for idx, ln in enumerate(cover):
    if ln.startswith("## 这本手册怎么用"):
        body_start = idx
        break
tmp = BUILD / "_tmp_cover.md"
tmp.write_text("\n".join(["# 使用说明"] + cover[body_start:]), encoding="utf-8")
convert(tmp)
doc.add_page_break()

# ---------- 各分部 ----------
for idx, (title, path) in enumerate(PARTS):
    if not path.exists():
        print("缺文件，跳过:", path)
        continue
    h = doc.add_heading(title, level=1)
    convert(path)
    print(f"已合并: {path.name}")
    if idx != len(PARTS) - 1:
        doc.add_page_break()

out_docx = OUT_DIR / "AI客服Agent-完整手册.docx"
doc.save(str(out_docx))
print(f"\n已生成: {out_docx}  ({out_docx.stat().st_size/1024:.0f} KB)")
print("段落数:", len(doc.paragraphs), "｜ 表格数:", len(doc.tables))

# ---------- 复制分册与截图 ----------
sub = OUT_DIR / "分册"
sub.mkdir(exist_ok=True)
copies = [
    (BUILD / "01-api.md", "01-API连接指南.md"),
    (BUILD / "02-deploy.md", "02-部署与运行.md"),
    (ROOT / "docs" / "03-知识点总览.md", "03-知识点总览.md"),
    (ROOT / "docs" / "05-面试问题与答案.md", "04-面试题库.md"),
    (BUILD / "06-resume.md", "05-简历两种写法.md"),
    (ROOT / "docs" / "01-项目介绍.md", "06-项目介绍.md"),
]
for src, name in copies:
    if src.exists():
        shutil.copy2(src, sub / name)

shots = OUT_DIR / "截图"
shots.mkdir(exist_ok=True)
for p in [
    ROOT / "screenshots" / "20-客服前端-HITL.png",
    ROOT / "screenshots" / "21-客服前端-审批后.png",
    ROOT / "screenshots" / "13-作业1-计算器多工具.png",
]:
    if p.exists():
        shutil.copy2(p, shots / p.name)

print("分册:", len(list(sub.glob('*.md'))), "｜ 截图:", len(list(shots.glob('*.png'))))
print("输出目录:", OUT_DIR)
