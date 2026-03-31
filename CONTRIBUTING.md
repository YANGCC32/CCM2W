# Contributing to CCM2W

感谢你愿意为 `CCM2W` 做贡献。

这个项目的目标很直接：让 Windows 用户可以把 AI 生成的 Markdown 内容更稳定地转换为 Word 文档，并尽量保留表格、LaTeX 数学公式、代码块和结构化格式。

## 贡献方式

欢迎以下类型的贡献：

- Bug 反馈
- 功能建议
- 文档改进
- UI 交互优化
- 转换稳定性修复
- 打包与发布流程改进

## 提交 Issue 前

如果你准备提交 Issue，建议尽量提供这些信息：

- 使用的系统版本，例如 Windows 10 / Windows 11
- 使用的是源码运行还是发布版 exe
- 输入的 Markdown 示例
- 实际结果
- 预期结果
- 是否涉及表格、数学公式、代码块或特殊字符

如果是转换问题，最好附一个最小可复现样例。

## 开发环境

建议使用：

- Python 3.11+
- Windows 10 / Windows 11

安装依赖：

```powershell
pip install -r requirements.txt
pip install pyinstaller pillow
```

运行程序：

```powershell
python CCM2W.py
```

准备 Pandoc：

```powershell
python prepare_pandoc.py
```

## 开发建议

- 保持界面轻量，避免引入过重依赖
- 优先保证 Markdown -> Word 的稳定性
- 对表格、LaTeX 数学公式、代码块相关改动要特别谨慎
- 尽量不要破坏当前发布脚本和打包流程
- 新增功能时，优先考虑普通用户的操作成本

## 提交代码建议

建议遵循这些基本原则：

- 提交前先运行程序，确保 GUI 能正常启动
- 如果改动涉及转换逻辑，至少做一次 `.docx` 导出验证
- 如果改动涉及发布流程，至少验证一次 `build_release.ps1`
- 提交说明尽量清晰，能直接反映修改目的

示例提交信息：

- `fix: improve pandoc detection on packaged build`
- `feat: add export filename timestamp strategy`
- `docs: rewrite README for GitHub release`

## Pull Request 建议

提交 PR 时，建议包含：

- 改动背景
- 改动内容
- 验证方式
- 是否影响打包或发布
- 是否影响现有用户操作流程

如果改动涉及 UI，附截图会更有帮助。

## 代码风格

- 保持实现简单直接
- 优先可读性
- 避免过度抽象
- 尽量与当前项目风格保持一致

## 发布相关

如果你的改动涉及发布，请同时检查这些文件是否需要更新：

- `README.md`
- `RELEASE_NOTES.md`
- `CHANGELOG.md`
- `packaging/windows_version_info.txt`

## 行为准则

请保持沟通友善、直接、尊重他人。

欢迎提出不同意见，但请尽量围绕问题本身、复现方式和可执行方案展开。
