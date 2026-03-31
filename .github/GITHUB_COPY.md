# GitHub 仓库文案

## 仓库首页简介短文案

### About 简短描述

```text
A lightweight Windows desktop app for converting AI-generated Markdown to Word (.docx) with support for tables, LaTeX math, and code blocks.
```

### 首页介绍短文案

```text
CCM2W is a lightweight Windows desktop app that helps turn AI-generated Markdown into Word documents (.docx) more reliably. It is designed for users who often copy content from ChatGPT, Claude, DeepSeek, Gemini, or other AI tools into Word and want to preserve tables, LaTeX math, code blocks, headings, and common formatting as much as possible.
```

### 中文版简介

```text
CCM2W 是一个面向 Windows 的轻量桌面工具，用于将 AI 生成的 Markdown 文本更稳定地转换为 Word 文档（.docx）。它特别适合经常把 ChatGPT、Claude、DeepSeek、Gemini 等工具生成内容整理进 Word 的用户，尽量保留表格、LaTeX 数学公式、代码块、标题层级和常见格式。
```

## Release 页面首发文案

### GitHub Release 标题

```text
CCM2W v1.2.1 - First Public Release
```

### GitHub Release 正文

```markdown
## 首次公开发布

CCM2W 是一个面向 Windows 的轻量桌面工具，用来把 AI 生成的 Markdown 文本转换为 Word 文档（.docx），尽量保留表格、LaTeX 数学公式、代码块、标题层级和常见格式。

这个工具主要用于解决一个很常见的问题：

- 从 ChatGPT、Claude、DeepSeek、Gemini 等 AI 工具复制 Markdown 到 Word 时
- 表格容易错乱
- 数学公式容易丢失或显示异常
- 代码块和排版结构容易损坏

CCM2W 基于 `tkinter + pypandoc + Pandoc` 构建，目标是提供一个轻量、直接、适合日常写作和办公场景的 Windows 小工具。

## 当前版本亮点

- 支持将 Markdown 导出为 `.docx`
- 支持表格、标题、粗体、斜体、代码块
- 支持 LaTeX 数学公式
  - 行内公式：`$...$`
  - 块级公式：`$$...$$`
- 支持从剪贴板粘贴 Markdown 内容
- 支持打开本地 Markdown 文件
- 默认按时间戳生成导出文件名，也支持手动修改
- 支持导出后自动打开文档或所在文件夹
- 提供独立 Windows `.exe`
- 发布版可内置 Pandoc，无需单独安装

## 下载与使用

1. 下载附件中的 `CCM2W.exe`
2. 双击运行
3. 粘贴 Markdown 内容，或打开本地 Markdown 文件
4. 点击“转换为 Word 并保存”
5. 选择保存位置后生成 `.docx`

## 适用系统

- Windows 10
- Windows 11

## 已知说明

- 数学公式的最终显示效果依赖 Pandoc 与 Microsoft Word 的兼容能力
- 极复杂 Markdown 扩展语法不保证与 Word 完全一致

## 相关链接

- README：查看项目介绍、运行方式和打包说明
- CHANGELOG：查看版本更新记录

欢迎反馈问题、提出建议，或提交改进想法。
```
