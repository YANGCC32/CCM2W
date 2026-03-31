# CCM2W

<p align="center">
  <img src="assets/ccm2w.png" alt="CCM2W Icon" width="120" />
</p>

<p align="center">
  一个面向 Windows 的轻量桌面工具，用来把 AI 生成的 Markdown 文本稳定转换为 Word 文档（.docx）。
</p>

<p align="center">
  尽量保留表格、LaTeX 数学公式、代码块、标题层级和常见格式，减少从 ChatGPT、Claude、DeepSeek、Gemini 等工具复制到 Word 时的格式损坏。
</p>

## 项目简介

直接把 Markdown 粘贴进 Word，通常会遇到这些问题：

- 表格结构错乱
- LaTeX 数学公式无法正常显示
- 代码块样式丢失
- 标题层级、粗体、斜体和特殊字符被破坏

`CCM2W` 的目标就是解决这些问题。

它基于：

- `tkinter`：提供轻量的 Windows 桌面 GUI
- `pypandoc`：Python 对 Pandoc 的封装
- `Pandoc`：负责高质量的 Markdown -> Word 转换

## 功能亮点

- 支持将 Markdown 文本导出为 `.docx`
- 优先保留表格、标题、粗体、斜体、代码块
- 支持 LaTeX 数学公式
  - 行内公式：`$...$`
  - 块级公式：`$$...$$`
- 支持从剪贴板直接粘贴内容
- 支持打开本地 `.md` / `.markdown` / `.txt` 文件
- 支持导出后自动打开文档或所在文件夹
- 默认按时间戳生成文件名，也支持手动修改
- 支持打包为独立 Windows `.exe`
- 发布版可内置 Pandoc，无需用户额外安装

## 界面操作

当前版本提供这些常用动作：

- `打开 Markdown`：读取本地 Markdown 文件
- `从剪贴板粘贴`：快速粘贴 AI 输出内容
- `插入示例`：加载示例 Markdown 进行测试
- `清空编辑区`：清空当前内容
- `转换为 Word 并保存`：导出 `.docx`

快捷键：

- `Ctrl + O`：打开 Markdown 文件
- `Ctrl + Shift + V`：从剪贴板粘贴
- `Ctrl + Enter`：直接导出 Word

## 适用场景

- 把 AI 生成的论文草稿整理进 Word
- 把带数学公式的 Markdown 内容导入 Word
- 把带表格和代码块的技术文档转换为 `.docx`
- 用于知识整理、技术写作、科研记录和办公文稿编辑

## 运行环境

- Windows 10 / Windows 11
- Python 3.11+（源码运行时）
- 无需单独安装 Microsoft Word 才能生成 `.docx`

## 安装依赖

```powershell
pip install -r requirements.txt
```

主要依赖：

- `pypandoc`
- `pyinstaller`：仅在打包时需要
- `pillow`：仅在重新生成图标时需要

## 本地运行

```powershell
python CCM2W.py
```

## 打包前准备 Pandoc

为了让打包后的 `.exe` 在没有 Python 和 Pandoc 的电脑上也能运行，先执行：

```powershell
python prepare_pandoc.py
```

这一步会把 Pandoc 下载到项目内的 `vendor/pandoc/` 目录。

## 一键构建发布版

```powershell
.\build_release.ps1
```

这条脚本会自动完成：

1. 生成应用图标
2. 下载并准备 Pandoc
3. 使用发布版 `spec` 打包 exe

生成结果：

```text
dist/CCM2W.exe
```

## 手动打包

```powershell
python tools/generate_icon.py
python prepare_pandoc.py
pyinstaller --noconfirm --clean CCM2W.release.spec
```

## 技术说明

### 为什么使用 Pandoc

在 `Markdown + 表格 + LaTeX 数学公式 + Word` 这个组合里，Pandoc 是目前最稳妥的方案之一。相比简单复制粘贴，它在这些方面更可靠：

- 表格结构解析更完整
- 数学公式支持更成熟
- 标题层级和格式保留更稳定
- 可直接输出 `.docx`

### 程序如何处理 Pandoc

程序运行时会按以下优先级查找 Pandoc：

1. 使用打包进 exe 的 `pandoc.exe`
2. 使用本地缓存目录中的 Pandoc
3. 如果都没有，尝试通过 `pypandoc.download_pandoc()` 自动下载

因此：

- 开发环境可直接运行源码
- 发布环境可直接使用 exe
- 离线分发时建议始终使用已内置 Pandoc 的发布版 exe

## 已验证内容

当前版本已验证以下流程可用：

- Markdown 转 `.docx`
- 表格转换
- LaTeX 数学公式转换
- 代码块保留
- GUI 正常启动
- 打包后的 exe 可运行
- exe 已附带图标和 Windows 版本信息

## 已知限制

- 数学公式最终显示效果仍依赖 Pandoc 与 Word 的兼容能力
- 极复杂的 Markdown 扩展语法不保证全部与 Word 完全一致
- 如果目标机器禁止联网，且 exe 未内置 Pandoc，则自动下载会失败


## 版本信息

- 当前版本：`1.2.1`

