---
name: pdf
description: "用于处理 PDF 文件的创建、读取、合并、表单填写、OCR 与文本编辑时。"
version: 1.1.0
author: Nous Research
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [pdf, documents, forms, ocr, text-extraction, reportlab, pypdf, pdfplumber, pymupdf, marker]
    category: productivity
    related_skills: [microsoft-office]
---

# PDF 技能

从结构化规格创建 PDF，构建并填写 AcroForm 表单（含版面检查与可视化叠加层），提取文本/表格/元数据，对页面执行合并/拆分/旋转/水印/图章盖印，导出页面图像，管理元数据与附件，以及加密/解密——使用 pypdf、reportlab 与 pdfplumber。两项已吸收的能力位于 references/ 中（执行这些任务前先阅读对应文件）：

- **扫描件/纯图像 PDF 与 OCR**（pymupdf 快速路径、marker-pdf 质量路径、scripts/extract_pymupdf.py + scripts/extract_marker.py）：`references/ocr-extraction.md`
- **通过自然语言提示编辑既有 PDF 内的文本**（nano-pdf CLI）：`references/nano-pdf-editing.md`

## 使用时机

- 以 PDF 形式生成报告、发票或多页文档。
- 从 JSON 规格构建可填写的 AcroForm（文本/复选框/单选/下拉），并先对版面做检查。
- 从 PDF 中提取文本、表格（JSON/CSV）、元数据或表单字段值。
- 合并、拆分、旋转、提取页面子集、加水印、在指定坐标处盖印文本/图像、加书签或压缩 PDF。
- 将页面导出为 PNG 以便视觉复核或移交 OCR；设置/清除文档元数据；添加/提取文件附件。
- 填写或扁平化 AcroForm 表单；使用密码加密或解密。
- **不适用于**扫描件/纯图像 PDF（使用 `references/ocr-extraction.md`），同样**不适用于**像素级精确的 HTML 转 PDF 渲染（使用无头浏览器）。

## 前置条件

- Python 3.10+，具备 `pypdf`、`reportlab`、`pdfplumber`。
- 用 `terminal` 挑选解释器。若 `python` 已能导入这些库，就用它（Hermes 的 Docker 镜像已附带这些库）。否则，当 `hermes` 在 PATH 上时，让 Hermes 在 Hermes 主目录下构建其共享的、版本固定的 documents 环境：它能经受容器重启、绝不触碰 Hermes 安装本身，并且可安全地由多个智能体同时运行。当 `hermes` 不在 PATH 上时（终端运行在没有 Hermes 的 Docker 沙箱中），该代码块会在沙箱主目录下用相同的固定版本构建一个 venv。请在每个文档技能中使用这段完全相同的代码块，以便它们共用同一个环境：

  ```bash
  python -c "import pypdf, reportlab, pdfplumber" 2>/dev/null && PY=python || if command -v hermes >/dev/null 2>&1; then
    PY="$(hermes pm environment documents --extra documents --extra documents-pdf)"
  else
    PY="$HOME/.cache/hermes-docs-venv/bin/python"
    "$PY" -c "import docx, openpyxl, pptx, reportlab, pypdf, pdfplumber, pypdfium2" 2>/dev/null || (
      # Safe to run from several agents at once: each caller builds a private venv,
      # a symlink publishes the first finished one atomically, the others delete theirs;
      # a published build is replaced and deleted only while it still fails to import.
      mkdir -p "$HOME/.cache" && cd "$HOME/.cache" && stage="$(mktemp -d hermes-docs-venv.XXXXXX)" || exit 1
      old="$(readlink hermes-docs-venv)"  # the published build, if any (another agent may have just published it)
      python3 -m venv "$stage" &&
        "$stage/bin/python" -m pip install -q --disable-pip-version-check python-docx==1.2.0 openpyxl==3.1.5 python-pptx==1.0.2 reportlab==5.1.3 pypdf==6.21.4 pdfplumber==0.11.11 pypdfium2==5.15.2 &&
        "$stage/bin/python" -c "import docx, openpyxl, pptx, reportlab, pypdf, pdfplumber, pypdfium2" &&
        if [ -z "$old" ]; then python3 -c 'import os, sys; os.symlink(*sys.argv[1:])' "$stage" hermes-docs-venv
        elif [ "$(readlink hermes-docs-venv)" = "$old" ] && ! "$old/bin/python" -c "import docx, openpyxl, pptx, reportlab, pypdf, pdfplumber, pypdfium2" 2>/dev/null; then
          ln -s "$stage" "$stage.lnk" && python3 -c 'import os, sys; os.replace(*sys.argv[1:])' "$stage.lnk" hermes-docs-venv &&
            case "$old" in hermes-docs-venv.??????) rm -rf "$old" ;; esac
        fi 2>/dev/null
      [ "$(readlink hermes-docs-venv)" = "$stage" ] || rm -rf "$stage" "$stage.lnk"
    )
  fi
  export PY
  "$PY" scripts/pdf_create.py --help
  ```

  用 `"$PY"` 运行下列每个辅助脚本。在 PowerShell 中（Hermes 运行在该宿主上，因此它在 PATH 上）：`$env:PY = hermes pm environment documents --extra documents --extra documents-pdf`。绝不要向运行 Hermes 的解释器或 `hermes pm environment` 的那个解释器中 `pip install`；两者都归 Hermes 所有。
- 页面栅格化（`pdf_page_image.py`、叠加层渲染）使用 `pypdfium2`，documents 环境已经具备它（若你的 `python` 缺少它，用上面的命令将 `PY` 切换到该环境），或使用 PATH 上 poppler 的 `pdftoppm`。脚本按 pypdfium2 → pdftoppm 的顺序回退，当两者都不存在时报告 `{"rendered": false, "missing": [...]}`（退出码 0）。
- 每个辅助脚本都惰性检查导入，并在依赖缺失时打印安装提示。

## 运行方式

所有辅助脚本都位于 `scripts/` 中且是 argparse CLI——使用 `terminal` 工具运行它们；每一个都支持 `--help`。它们严格以 UTF-8 读写 JSON，将 JSON 结果打印到 stdout，并在失败时以非零码退出。

```bash
python scripts/pdf_create.py spec.json -o out.pdf         # build PDF from JSON spec
python scripts/pdf_make_form.py formspec.json -o form.pdf # build fillable AcroForm from JSON spec
python scripts/pdf_form_layout.py formspec.json           # lint form layout BEFORE building
python scripts/pdf_form_layout.py formspec.json --render-overlay boxes.png [--pdf form.pdf]
python scripts/pdf_read.py doc.pdf --text                 # per-page text (JSON)
python scripts/pdf_read.py doc.pdf --tables --csv-dir t/  # tables to JSON + CSV files
python scripts/pdf_read.py doc.pdf --meta                 # metadata, page sizes, encrypted/scanned flags
python scripts/pdf_read.py form.pdf --fields              # form fields: name, type, value
python scripts/pdf_merge.py a.pdf b.pdf -o merged.pdf [--bookmarks]
python scripts/pdf_split.py doc.pdf --pages 1-3,7 -o part.pdf [--rotate 90]
python scripts/pdf_fill_form.py form.pdf --fields-json values.json -o filled.pdf [--flatten]
python scripts/pdf_secure.py doc.pdf --encrypt -o enc.pdf --user-password your-password
python scripts/pdf_secure.py enc.pdf --decrypt -o dec.pdf --password your-password
python scripts/pdf_watermark.py doc.pdf --stamp mark.pdf -o stamped.pdf [--under]
python scripts/pdf_stamp.py doc.pdf -o out.pdf --text "DRAFT" --x 150 --y 400 \
    --font-size 60 --rotation 45 --opacity 0.3 --color "#cc0000" [--pages 1-3]
python scripts/pdf_stamp.py doc.pdf -o out.pdf --image sig.png --x 400 --y 60 --width 120
python scripts/pdf_page_image.py doc.pdf --pages 1-3 --dpi 150 --out-dir imgs/
python scripts/pdf_meta.py doc.pdf --set-meta --title "T" --author "A" -o out.pdf
python scripts/pdf_meta.py doc.pdf --attach data.csv -o out.pdf
python scripts/pdf_meta.py doc.pdf --list-attachments | --extract-attachments dir/
```

## 快速参考

| 任务 | 工具 | 命令 / API |
|---|---|---|
| 创建文档（标题、表格、图像） | reportlab platypus | `pdf_create.py spec.json -o out.pdf` |
| 构建可填写表单 | reportlab acroForm | `pdf_make_form.py formspec.json -o form.pdf` |
| 检查表单版面 / 渲染叠加层图像 | pure python + PIL | `pdf_form_layout.py formspec.json [--render-overlay o.png]` |
| 逐页文本 | pdfplumber | `pdf_read.py f.pdf --text` |
| 表格 → JSON/CSV | pdfplumber | `pdf_read.py f.pdf --tables` |
| 元数据 / 尺寸 / 加密 / 扫描 | pypdf + pdfplumber | `pdf_read.py f.pdf --meta` |
| 合并（+ 大纲） | pypdf | `pdf_merge.py a.pdf b.pdf -o m.pdf` |
| 拆分 / 提取 / 旋转 | pypdf | `pdf_split.py f.pdf --pages 2-5 --rotate 90` |
| 列出 / 填写 / 扁平化表单 | pypdf | `pdf_read.py --fields`、`pdf_fill_form.py` |
| 加密 / 解密（AES-256） | pypdf | `pdf_secure.py --encrypt/--decrypt` |
| 给 PDF 页面加水印 / 盖印 | pypdf | `pdf_watermark.py f.pdf --stamp w.pdf` |
| 在坐标处盖印文本/图像 | reportlab + pypdf | `pdf_stamp.py f.pdf --text "Sign here" --x 400 --y 60` |
| 页面 → PNG（复核 / 移交 OCR） | pypdfium2 或 pdftoppm | `pdf_page_image.py f.pdf --pages 1-3 --out-dir imgs/` |
| 设置/清除元数据、附件 | pypdf | `pdf_meta.py --set-meta / --attach / --extract-attachments` |
| 压缩内容流 | pypdf | `pdf_split.py f.pdf --pages 1-N --compress` |

## 操作流程

1. **先检查。** 运行 `pdf_read.py file.pdf --meta`。检查 `encrypted`（若为 true，先用 `pdf_secure.py --decrypt` 解密）与 `likely_scanned_pages`。若页面是纯图像，用 `pdf_page_image.py --pages <scanned> --dpi 300 --out-dir imgs/` 导出它们，并把 PNG 交给 `references/ocr-extraction.md` 技能处理——不要把空文本报告为“无内容”。
2. **创建。** 用 `write_file` 编写 JSON 规格（元素：`heading`、`paragraph`、`table`、`image`、`pagebreak`；可选 `title`/`author` 元数据；页码会自动添加），然后运行 `pdf_create.py`。若版面重要，用 `vision_analyze` 在渲染出的页面图像上做视觉核验。
3. **提取。** `--text` 给出逐页字符串的 JSON 列表；`--tables` 给出每页的行数组，也可输出 CSV 文件。用 `read_file` 读取结果；绝不要直接目视检查二进制 PDF。
4. **操作。** `pdf_merge.py` 负责拼接，并可为每个源文件添加一个书签；`pdf_split.py` 处理页面范围（从 1 开始计数，例如 `1-3,5,9-`）、以 90° 为步进的旋转，以及 `--compress`。加水印的做法是准备一个单页图章 PDF（例如通过 `pdf_create.py`），再用 `pdf_watermark.py` 叠加它；对于单行式图章（"sign here"、对角 DRAFT、角标），使用 `pdf_stamp.py` 在明确坐标处盖印文本或图像。
5. **构建表单。** 编写一份表单规格 JSON（字段用 `label_box`/`entry_box`，单位是 PDF 点——见 `references/forms.md`），用 `pdf_form_layout.py` 做检查并修正每个被报告的问题，可选地用 `vision_analyze` 复核 `--render-overlay` 生成的 PNG，然后用 `pdf_make_form.py` 构建，并用 `pdf_read.py --fields` 确认。
6. **填写表单。** 列出字段（`--fields`）以得知准确名称与类型，用 `write_file` 编写 `{"FieldName": "value"}` 形式的 UTF-8 JSON（复选框接受 `true`/`false`；单选/选择值必须匹配字段的导出选项），然后运行 `pdf_fill_form.py`。再用 `--fields` 重新读取以确认值已写入。
7. **元数据与附件。** `pdf_meta.py --set-meta` 写入 Title/Author/Subject/Keywords（DocInfo）；`--clear-meta` 清除它们；`--attach`/`--list-attachments`/`--extract-attachments` 往返处理嵌入文件。
8. **保护。** 使用不同的用户密码/所有者密码并以 AES-256 加密。要移除你所知道的密码，`--decrypt` 会写出未加密的副本。
9. **核验**（见下文）之后再报告成功。

## 易错点

- **扫描件 PDF**：`extract_text()` 为空再加上页面图像，意味着没有文本层。转到 `references/ocr-extraction.md`；不要编造文本。
- **扁平化的局限**：`pdf_fill_form.py --flatten` 使用 pypdf 的扁平化支持，它将控件外观转换为页面内容。它对纯文本字段与复选框可靠，但可能丢弃或错误渲染奇特的控件（富文本、自定义外观流、某些单选组）。用 `vision_analyze` 对扁平化输出做视觉核验；若需万无一失的扁平化，可退而使用外部渲染器（例如 Ghostscript，或 `pdftoppm` + 重新组装）。
- **NeedAppearances**：填写之后，查看器只有在存在外观流时才渲染值。填写脚本会设置 AcroForm 的 `NeedAppearances` 标志，以便符合规范的查看器重新生成它们；某些极简查看器会忽略它——若显示保真度重要，就做扁平化。
- **非拉丁表单值**：值被正确存储（UTF-16），但字段的默认字体可能缺少字形，因此查看器可能显示为空白，尽管数据能够往返。要用 `--fields` 核验，而不只是看视觉效果。
- **压缩预期**：`--compress` 只对内容流做 deflate。典型节省为 0–20%；对以图像为主或流已被压缩的 PDF 毫无作用。它不能替代图像降采样（那属于 Ghostscript 的领域）。
- **权限标志不具强制力**：所有者密码的权限位（禁止打印、禁止复制）只是查看器可能遵守的礼貌请求；任何库（包括 pypdf）都能读取并剥离它们。只有用户密码才通过加密真正控制内容访问。绝不要将权限标志当作安全保障。
- **表格提取是启发式的**：pdfplumber 依据框线/单词对齐来检测表格；无边框或合并单元格的表格可能需要调整 `table_settings` 或手动清理结果。
- **页面索引**：辅助 CLI 接受从 1 开始的页码；pypdf API 从 0 开始。脚本会做转换——不要重复转换。
- **旋转图章的文本提取**：pdfplumber 的行分组会会使旋转后的字形排列混乱（一个 45° 的 "DRAFT" 会被提取成零散字母）；请改用 `pypdf` 的 `extract_text()` 或渲染图像来核验旋转图章。
- **单选组**：reportlab 每组需要 ≥2 个 `radio()` 控件，填写需要带斜杠的导出值（`"/red"`），且扁平化保真度对单选最差——见 `references/forms.md`。
- **元数据范围**：`pdf_meta.py` 只写入经典的 DocInfo 字典；嵌入的 XMP 元数据（若有）保持不动，在某些查看器中可能显示不同的值。
- **PDF/A 超出范围**：pypdf/reportlab 无法生成或校验符合规范的 PDF/A。若需要归档合规性，通过 `terminal` 工具运行 Ghostscript（例如 `gs -dPDFA=2 -dPDFACompatibilityPolicy=1 -sColorConversionStrategy=UseDeviceIndependentColor -sDEVICE=pdfwrite -o out.pdf in.pdf`，配合合适的 ICC 配置文件），并用 veraPDF 校验——两者都是外部安装，且结果仍需校验，而非假定。
- 旋转必须是 90 的倍数；加密输入在任何其他操作之前都必须先解密。

## 核验

- 创建/合并/拆分之后：`pdf_read.py out.pdf --meta`——确认 `page_count`，以及（若做过旋转）逐页的 `rotation`。
- 提取之后：检查 JSON 非空，并抽查一个已知字符串或单元格。
- 表单设计循环：`pdf_form_layout.py spec.json` 必须以 0 退出；然后 `--render-overlay boxes.png --pdf form.pdf` 并用 `vision_analyze` 复核该 PNG（红色 = 带字段名的填写框，蓝色 = 标签框），询问是否存在重叠、错位以及标签脱离其字段的情况。迭代 规格 → 检查 → 叠加层，直至无问题。
- 构建表单之后：`pdf_read.py form.pdf --fields` 列出规格中的每个字段，类型与选项正确。
- 填写表单之后：`pdf_read.py filled.pdf --fields` 并比较取值（精确匹配，包括非 ASCII）。
- 盖印之后：重新提取文本（旋转图章用 pypdf），或用 `pdf_page_image.py` 渲染页面并用 `vision_analyze` 检查。
- 修改元数据/附件之后：`pdf_read.py --meta` / `pdf_meta.py --list-attachments`，并重新提取一个附件做字节比较。
- 加密之后：`--meta` 显示 `"encrypted": true`，且不带密码打开会失败；解密之后，文本提取与原文件一致。
- 对任何视觉性的内容（水印、扁平化表单），都要渲染并用 `vision_analyze` 检查。
