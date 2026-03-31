"""
CCM2W - Copy Chat Markdown to Word

Third-party libraries:
    pip install pypandoc
    pip install pyinstaller   # only needed when packaging to .exe

Packaging tip:
    1. Run `python prepare_pandoc.py` first to download a local Pandoc copy.
    2. Bundle the `vendor/pandoc` folder with PyInstaller so the final exe
       can run on machines without a separate Pandoc installation.
"""

from __future__ import annotations

import ctypes
from datetime import datetime
import json
import os
import re
import sys
import threading
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText

try:
    import pypandoc
    PYPANDOC_IMPORT_ERROR = None
except ModuleNotFoundError as exc:  # pragma: no cover - depends on environment
    pypandoc = None
    PYPANDOC_IMPORT_ERROR = exc


APP_NAME = "CCM2W"
APP_VERSION = "1.2.1"
WINDOW_TITLE = f"CCM2W {APP_VERSION} | Markdown 转 Word"
WINDOW_SIZE = "1040x760"
WINDOW_MIN_SIZE = (820, 620)
PANDOC_FILENAME = "pandoc.exe"
DOCX_EXTENSION = ".docx"
DEFAULT_OUTPUT_STEM = "CCM2W-output"
SETTINGS_FILENAME = "settings.json"
MARKDOWN_FORMAT = (
    "markdown"
    "+tex_math_dollars"
    "+pipe_tables"
    "+grid_tables"
    "+fenced_code_blocks"
    "+backtick_code_blocks"
    "+raw_tex"
    "+strikeout"
    "+task_lists"
)
SAMPLE_MARKDOWN = """# AI 生成内容示例

这里是一段 **粗体**、*斜体* 和 `行内代码`。

## 表格

| 模块 | 状态 | 说明 |
|---|---|---|
| 表格 | 已支持 | 保留 Word 表格结构 |
| 数学公式 | 已支持 | 支持 `$E=mc^2$` 与块级公式 |
| 代码块 | 已支持 | 保留等宽字体与代码段 |

## 数学公式

行内公式：$a^2+b^2=c^2$

块级公式：

$$
\\int_0^1 x^2 dx = \\frac{1}{3}
$$

## 代码块

```python
def greet(name: str) -> None:
    print(f"Hello, {name}")
```
"""


def app_base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def resource_dir() -> Path:
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return app_base_dir()


def app_data_dir() -> Path:
    local_app_data = os.getenv("LOCALAPPDATA")
    if local_app_data:
        return Path(local_app_data) / APP_NAME
    return app_base_dir() / "app-data"


def settings_path() -> Path:
    return app_data_dir() / SETTINGS_FILENAME


def ensure_windows_dpi_awareness() -> None:
    if sys.platform != "win32":
        return

    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def default_settings() -> dict[str, object]:
    return {
        "last_save_dir": "",
        "open_file_after_export": True,
        "open_folder_after_export": False,
        "window_geometry": WINDOW_SIZE,
    }


def load_settings() -> dict[str, object]:
    settings = default_settings()
    path = settings_path()
    if not path.exists():
        return settings

    try:
        with path.open("r", encoding="utf-8") as handle:
            raw = json.load(handle)
    except (OSError, json.JSONDecodeError):
        return settings

    if isinstance(raw, dict):
        settings.update(raw)
    return settings


def save_settings(settings: dict[str, object]) -> None:
    path = settings_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(settings, handle, ensure_ascii=False, indent=2)


def bundled_pandoc_candidates() -> list[Path]:
    candidates = [
        resource_dir() / "pandoc" / PANDOC_FILENAME,
        app_base_dir() / "pandoc" / PANDOC_FILENAME,
        app_base_dir() / "vendor" / "pandoc" / PANDOC_FILENAME,
    ]
    return [path for path in candidates if path.exists()]


def user_pandoc_dir() -> Path:
    return app_data_dir() / "pandoc"


def find_pandoc_executable(search_root: Path) -> Path | None:
    if not search_root.exists():
        return None

    direct_hit = search_root / PANDOC_FILENAME
    if direct_hit.exists():
        return direct_hit

    for path in search_root.rglob(PANDOC_FILENAME):
        if path.is_file():
            return path
    return None


def require_pypandoc() -> None:
    if PYPANDOC_IMPORT_ERROR is not None:
        raise RuntimeError(
            "未安装 pypandoc。请先执行：pip install pypandoc"
        ) from PYPANDOC_IMPORT_ERROR


def point_pypandoc_to(executable: Path) -> Path:
    require_pypandoc()
    resolved = executable.resolve()
    os.environ["PYPANDOC_PANDOC"] = str(resolved)
    pypandoc.pandoc_path = str(resolved)
    return resolved


def ensure_pandoc_available(download_if_missing: bool = True) -> Path:
    require_pypandoc()
    for candidate in bundled_pandoc_candidates():
        return point_pypandoc_to(candidate)

    cached = find_pandoc_executable(user_pandoc_dir())
    if cached:
        return point_pypandoc_to(cached)

    try:
        current = Path(pypandoc.get_pandoc_path())
        if current.exists():
            return point_pypandoc_to(current)
    except OSError:
        pass

    if not download_if_missing:
        raise RuntimeError("未找到 Pandoc。")

    target_dir = user_pandoc_dir()
    target_dir.mkdir(parents=True, exist_ok=True)

    try:
        pypandoc.download_pandoc(targetfolder=str(target_dir))
    except Exception as exc:  # pragma: no cover - depends on runtime network
        raise RuntimeError(
            "未检测到 Pandoc，且自动下载失败。"
            "请联网后重试，或先运行 prepare_pandoc.py 预下载 Pandoc 再打包。"
        ) from exc

    downloaded = find_pandoc_executable(target_dir)
    if downloaded:
        return point_pypandoc_to(downloaded)

    raise RuntimeError("Pandoc 下载完成，但程序未找到 pandoc.exe。")


def normalize_output_path(raw_path: str) -> Path:
    output_path = Path(raw_path)
    if output_path.suffix.lower() != DOCX_EXTENSION:
        output_path = output_path.with_suffix(DOCX_EXTENSION)
    return output_path


def sanitize_filename(name: str) -> str:
    cleaned = re.sub(r"[<>:\"/\\\\|?*]+", "-", name).strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    cleaned = cleaned.strip(". ")
    return cleaned[:80] or DEFAULT_OUTPUT_STEM


def generate_timestamped_filename() -> str:
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return f"{DEFAULT_OUTPUT_STEM}-{timestamp}"


def read_markdown_file(path: Path) -> str:
    encodings = ["utf-8-sig", "utf-8", "gb18030", "utf-16"]
    for encoding in encodings:
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    return path.read_text(encoding="utf-8", errors="replace")


def open_with_shell(path: Path) -> None:
    if sys.platform == "win32":
        os.startfile(str(path))
        return
    raise RuntimeError("当前平台不支持直接打开文件。")


def convert_markdown_to_docx(markdown_text: str, output_path: Path) -> None:
    ensure_pandoc_available(download_if_missing=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    extra_args = [
        "--standalone",
        "--wrap=none",
    ]

    pypandoc.convert_text(
        source=markdown_text,
        to="docx",
        format=MARKDOWN_FORMAT,
        outputfile=str(output_path),
        extra_args=extra_args,
    )


class CCM2WApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(WINDOW_TITLE)
        self.root.minsize(*WINDOW_MIN_SIZE)

        self.settings = load_settings()
        self.icon_image: tk.PhotoImage | None = None
        self.is_busy = False
        self.filename_manually_edited = False

        self.status_var = tk.StringVar(
            value="准备就绪。粘贴 Markdown、选择保存位置，然后导出 Word。"
        )
        self.metrics_var = tk.StringVar(value="0 行 | 0 字符")
        self.filename_var = tk.StringVar(value=generate_timestamped_filename())
        self.open_file_var = tk.BooleanVar(
            value=bool(self.settings.get("open_file_after_export", True))
        )
        self.open_folder_var = tk.BooleanVar(
            value=bool(self.settings.get("open_folder_after_export", False))
        )

        self._restore_geometry()
        self._build_style()
        self._build_menu()
        self._build_ui()
        self._load_window_icon()
        self._bind_shortcuts()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self._update_editor_metrics()

    def _restore_geometry(self) -> None:
        geometry = str(self.settings.get("window_geometry", WINDOW_SIZE) or WINDOW_SIZE)
        self.root.geometry(geometry)

    def _build_style(self) -> None:
        style = ttk.Style()
        if "vista" in style.theme_names():
            style.theme_use("vista")
        elif "clam" in style.theme_names():
            style.theme_use("clam")

        style.configure("Toolbar.TButton", padding=(10, 6), font=("Microsoft YaHei UI", 10))
        style.configure("Primary.TButton", padding=(18, 10), font=("Microsoft YaHei UI", 10, "bold"))
        style.configure("Meta.TLabel", foreground="#506070", font=("Microsoft YaHei UI", 9))
        style.configure("Status.TLabel", foreground="#24445d", font=("Microsoft YaHei UI", 10))
        style.configure("Option.TCheckbutton", font=("Microsoft YaHei UI", 9))

    def _build_menu(self) -> None:
        menubar = tk.Menu(self.root)
        self.root.option_add("*tearOff", False)

        file_menu = tk.Menu(menubar)
        file_menu.add_command(label="打开 Markdown...", command=self.open_markdown_file)
        file_menu.add_command(label="导出为 Word", command=self.start_conversion)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.on_close)
        menubar.add_cascade(label="文件", menu=file_menu)

        edit_menu = tk.Menu(menubar)
        edit_menu.add_command(label="从剪贴板粘贴", command=self.paste_from_clipboard)
        edit_menu.add_command(label="插入示例内容", command=self.insert_sample_markdown)
        edit_menu.add_command(label="清空编辑区", command=self.clear_editor)
        menubar.add_cascade(label="编辑", menu=edit_menu)

        help_menu = tk.Menu(menubar)
        help_menu.add_command(label="关于 CCM2W", command=self.show_about)
        menubar.add_cascade(label="帮助", menu=help_menu)

        self.root.config(menu=menubar)

    def _build_ui(self) -> None:
        container = ttk.Frame(self.root, padding=18)
        container.pack(fill="both", expand=True)
        container.columnconfigure(0, weight=1)
        container.rowconfigure(3, weight=1)

        hero = tk.Frame(container, bg="#0f6cbd", bd=0, highlightthickness=0)
        hero.grid(row=0, column=0, sticky="ew")
        hero.columnconfigure(0, weight=1)

        title = tk.Label(
            hero,
            text="CCM2W",
            bg="#0f6cbd",
            fg="white",
            font=("Microsoft YaHei UI", 22, "bold"),
            padx=18,
            pady=14,
        )
        title.grid(row=0, column=0, sticky="w")

        subtitle = tk.Label(
            hero,
            text="面向 Windows 的 Markdown 转 Word 工具，优先保留表格、LaTeX 数学公式、代码块和标题结构。",
            bg="#0f6cbd",
            fg="#d8ecff",
            font=("Microsoft YaHei UI", 10),
            padx=18,
            pady=0,
        )
        subtitle.grid(row=1, column=0, sticky="w", pady=(0, 14))

        version_badge = tk.Label(
            hero,
            text=f"Version {APP_VERSION}",
            bg="white",
            fg="#0f6cbd",
            font=("Segoe UI Semibold", 9),
            padx=12,
            pady=6,
        )
        version_badge.grid(row=0, column=1, rowspan=2, sticky="e", padx=18)

        toolbar = ttk.Frame(container, padding=(0, 14, 0, 10))
        toolbar.grid(row=1, column=0, sticky="ew")

        self.open_button = ttk.Button(
            toolbar,
            text="打开 Markdown",
            style="Toolbar.TButton",
            command=self.open_markdown_file,
        )
        self.open_button.pack(side="left")

        self.paste_button = ttk.Button(
            toolbar,
            text="从剪贴板粘贴",
            style="Toolbar.TButton",
            command=self.paste_from_clipboard,
        )
        self.paste_button.pack(side="left", padx=(8, 0))

        self.sample_button = ttk.Button(
            toolbar,
            text="插入示例",
            style="Toolbar.TButton",
            command=self.insert_sample_markdown,
        )
        self.sample_button.pack(side="left", padx=(8, 0))

        self.clear_button = ttk.Button(
            toolbar,
            text="清空编辑区",
            style="Toolbar.TButton",
            command=self.clear_editor,
        )
        self.clear_button.pack(side="left", padx=(8, 0))

        shortcut_hint = ttk.Label(
            toolbar,
            text="快捷键：Ctrl+O 打开  Ctrl+Shift+V 粘贴  Ctrl+Enter 导出",
            style="Meta.TLabel",
        )
        shortcut_hint.pack(side="right")

        export_frame = ttk.Frame(container)
        export_frame.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        export_frame.columnconfigure(1, weight=1)

        name_label = ttk.Label(export_frame, text="导出文件名：", font=("Microsoft YaHei UI", 10))
        name_label.grid(row=0, column=0, sticky="w")

        self.filename_entry = ttk.Entry(
            export_frame,
            textvariable=self.filename_var,
            font=("Microsoft YaHei UI", 10),
        )
        self.filename_entry.grid(row=0, column=1, sticky="ew", padx=(8, 8))
        self.filename_entry.bind("<KeyRelease>", self._on_filename_edited)

        filename_hint = ttk.Label(
            export_frame,
            text="默认按时间命名，可手动修改",
            style="Meta.TLabel",
        )
        filename_hint.grid(row=0, column=2, sticky="e")

        editor_meta = ttk.Frame(container)
        editor_meta.grid(row=3, column=0, sticky="nsew")
        editor_meta.columnconfigure(0, weight=1)
        editor_meta.rowconfigure(1, weight=1)

        helper = ttk.Label(
            editor_meta,
            text="支持 Pandoc Markdown：标题、表格、粗斜体、代码块、`$行内公式$`、`$$块级公式$$`、特殊字符。",
            style="Meta.TLabel",
        )
        helper.grid(row=0, column=0, sticky="w", pady=(0, 8))

        self.editor = ScrolledText(
            editor_meta,
            wrap="word",
            undo=True,
            font=("Consolas", 11),
            padx=14,
            pady=14,
            relief="solid",
            borderwidth=1,
            insertwidth=2,
        )
        self.editor.grid(row=1, column=0, sticky="nsew")
        self.editor.bind("<<Modified>>", self._on_editor_modified)

        footer = ttk.Frame(container, padding=(0, 12, 0, 0))
        footer.grid(row=4, column=0, sticky="ew")
        footer.columnconfigure(1, weight=1)

        options_frame = ttk.Frame(footer)
        options_frame.grid(row=0, column=0, sticky="w")

        self.open_file_check = ttk.Checkbutton(
            options_frame,
            text="导出后打开文档",
            variable=self.open_file_var,
            style="Option.TCheckbutton",
        )
        self.open_file_check.pack(side="left")

        self.open_folder_check = ttk.Checkbutton(
            options_frame,
            text="导出后打开所在文件夹",
            variable=self.open_folder_var,
            style="Option.TCheckbutton",
        )
        self.open_folder_check.pack(side="left", padx=(12, 0))

        progress_frame = ttk.Frame(footer)
        progress_frame.grid(row=0, column=1, sticky="ew", padx=(18, 18))
        progress_frame.columnconfigure(0, weight=1)

        self.progress = ttk.Progressbar(progress_frame, mode="indeterminate")
        self.progress.grid(row=0, column=0, sticky="ew")

        self.convert_button = ttk.Button(
            footer,
            text="转换为 Word 并保存",
            style="Primary.TButton",
            command=self.start_conversion,
        )
        self.convert_button.grid(row=0, column=2, sticky="e")

        status_row = ttk.Frame(container)
        status_row.grid(row=5, column=0, sticky="ew", pady=(8, 0))
        status_row.columnconfigure(0, weight=1)

        self.status_label = ttk.Label(
            status_row,
            textvariable=self.status_var,
            style="Status.TLabel",
        )
        self.status_label.grid(row=0, column=0, sticky="w")

        self.metrics_label = ttk.Label(
            status_row,
            textvariable=self.metrics_var,
            style="Meta.TLabel",
        )
        self.metrics_label.grid(row=0, column=1, sticky="e")

    def _load_window_icon(self) -> None:
        icon_ico = resource_dir() / "assets" / "ccm2w.ico"
        icon_png = resource_dir() / "assets" / "ccm2w.png"

        try:
            if icon_ico.exists():
                self.root.iconbitmap(default=str(icon_ico))
        except Exception:
            pass

        try:
            if icon_png.exists():
                self.icon_image = tk.PhotoImage(file=str(icon_png))
                self.root.iconphoto(True, self.icon_image)
        except Exception:
            self.icon_image = None

    def _bind_shortcuts(self) -> None:
        self.root.bind("<Control-o>", self._shortcut_open)
        self.root.bind("<Control-O>", self._shortcut_open)
        self.root.bind("<Control-Return>", self._shortcut_convert)
        self.root.bind("<Control-Shift-V>", self._shortcut_paste)
        self.root.bind("<Control-Shift-v>", self._shortcut_paste)

    def _shortcut_open(self, _event: tk.Event) -> str:
        self.open_markdown_file()
        return "break"

    def _shortcut_convert(self, _event: tk.Event) -> str:
        self.start_conversion()
        return "break"

    def _shortcut_paste(self, _event: tk.Event) -> str:
        self.paste_from_clipboard()
        return "break"

    def _on_editor_modified(self, _event: tk.Event) -> None:
        if not self.editor.edit_modified():
            return
        self.editor.edit_modified(False)
        self._update_editor_metrics()

    def _on_filename_edited(self, _event: tk.Event) -> None:
        self.filename_manually_edited = True

    def _update_editor_metrics(self) -> None:
        content = self.editor.get("1.0", "end-1c")
        lines = len(content.splitlines()) if content else 0
        characters = len(content)
        self.metrics_var.set(f"{lines} 行 | {characters} 字符")

    def _replace_editor_content(self, text: str) -> None:
        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", text)
        self.editor.edit_modified(False)
        self.editor.focus_set()
        self._update_editor_metrics()

    def open_markdown_file(self) -> None:
        file_path = filedialog.askopenfilename(
            title="打开 Markdown 文件",
            filetypes=[
                ("Markdown 文件", "*.md *.markdown *.txt"),
                ("所有文件", "*.*"),
            ],
        )
        if not file_path:
            return

        path = Path(file_path)
        try:
            text = read_markdown_file(path)
        except OSError as exc:
            messagebox.showerror("打开失败", f"无法读取文件：\n{path}\n\n{exc}")
            return

        self._replace_editor_content(text)
        self.status_var.set(f"已载入文件：{path}")

    def paste_from_clipboard(self) -> None:
        try:
            clipboard_text = self.root.clipboard_get()
        except tk.TclError:
            messagebox.showwarning("剪贴板为空", "当前剪贴板中没有可用的文本内容。")
            return

        if not clipboard_text.strip():
            messagebox.showwarning("剪贴板为空", "当前剪贴板中没有可用的文本内容。")
            return

        current = self.editor.get("1.0", "end-1c").strip()
        if current:
            self.editor.insert("insert", clipboard_text)
        else:
            self._replace_editor_content(clipboard_text)

        self.editor.focus_set()
        self._update_editor_metrics()
        self.status_var.set("已从剪贴板粘贴内容。")

    def insert_sample_markdown(self) -> None:
        existing = self.editor.get("1.0", "end-1c").strip()
        if existing:
            confirmed = messagebox.askyesno(
                "插入示例",
                "当前编辑区已有内容，插入示例会覆盖现有文本。是否继续？",
            )
            if not confirmed:
                return

        self._replace_editor_content(SAMPLE_MARKDOWN)
        self.status_var.set("已插入示例内容。")

    def clear_editor(self) -> None:
        existing = self.editor.get("1.0", "end-1c").strip()
        if not existing:
            return

        confirmed = messagebox.askyesno(
            "清空编辑区",
            "确认清空当前 Markdown 内容吗？",
        )
        if not confirmed:
            return

        self._replace_editor_content("")
        if not self.filename_manually_edited:
            self.filename_var.set(generate_timestamped_filename())
        self.status_var.set("编辑区已清空。")

    def get_initial_save_dir(self) -> str:
        saved = str(self.settings.get("last_save_dir", "") or "").strip()
        if saved and Path(saved).exists():
            return saved

        documents = Path.home() / "Documents"
        if documents.exists():
            return str(documents)
        return str(app_base_dir())

    def start_conversion(self) -> None:
        if self.is_busy:
            return

        markdown_text = self.editor.get("1.0", "end").strip()
        if not markdown_text:
            messagebox.showwarning("没有内容", "请先粘贴 Markdown 内容，再执行转换。")
            return

        suggested_stem = sanitize_filename(
            self.filename_var.get().strip() or generate_timestamped_filename()
        )
        self.filename_var.set(suggested_stem)

        output_file = filedialog.asksaveasfilename(
            title="保存 Word 文档",
            defaultextension=DOCX_EXTENSION,
            filetypes=[("Word 文档", "*.docx")],
            initialdir=self.get_initial_save_dir(),
            initialfile=f"{suggested_stem}{DOCX_EXTENSION}",
        )
        if not output_file:
            self.status_var.set("已取消导出。")
            return

        output_path = normalize_output_path(output_file)
        self.settings["last_save_dir"] = str(output_path.parent)
        self._set_busy(True, "正在检查 Pandoc 并转换文档，请稍候...")

        worker = threading.Thread(
            target=self._run_conversion,
            args=(markdown_text, output_path),
            daemon=True,
        )
        worker.start()

    def _run_conversion(self, markdown_text: str, output_path: Path) -> None:
        try:
            convert_markdown_to_docx(markdown_text, output_path)
        except Exception as exc:
            self.root.after(0, lambda: self._handle_error(exc))
            return

        self.root.after(0, lambda: self._handle_success(output_path))

    def _handle_success(self, output_path: Path) -> None:
        self._set_busy(False, f"转换完成，文件已保存到：{output_path}")
        self._persist_settings()
        if not self.filename_manually_edited:
            self.filename_var.set(generate_timestamped_filename())

        opened_items: list[str] = []
        try:
            if self.open_file_var.get():
                open_with_shell(output_path)
                opened_items.append("Word 文档")
            if self.open_folder_var.get():
                open_with_shell(output_path.parent)
                opened_items.append("所在文件夹")
        except Exception as exc:
            messagebox.showwarning("打开结果失败", f"文档已生成，但自动打开时出错：\n{exc}")

        suffix = ""
        if opened_items:
            suffix = "\n\n已自动打开：" + "、".join(opened_items)

        messagebox.showinfo("转换成功", f"Word 文档已生成：\n{output_path}{suffix}")

    def _handle_error(self, error: Exception) -> None:
        self._set_busy(False, "转换失败，请检查提示信息后重试。")
        message = str(error).strip() or repr(error)
        messagebox.showerror(
            "转换失败",
            "生成 Word 文档时发生错误：\n\n"
            f"{message}\n\n"
            "如果提示 Pandoc 缺失，请联网重试，或先运行 prepare_pandoc.py 预下载后再打包。",
        )

    def _set_busy(self, busy: bool, message: str) -> None:
        self.is_busy = busy
        state = "disabled" if busy else "normal"
        widgets = [
            self.open_button,
            self.paste_button,
            self.sample_button,
            self.clear_button,
            self.convert_button,
            self.filename_entry,
            self.open_file_check,
            self.open_folder_check,
        ]
        for widget in widgets:
            widget.config(state=state)

        if busy:
            self.progress.start(10)
        else:
            self.progress.stop()

        self.status_var.set(message)

    def show_about(self) -> None:
        messagebox.showinfo(
            "关于 CCM2W",
            "CCM2W\n"
            f"版本：{APP_VERSION}\n\n"
            "用途：将 AI 生成的 Markdown 文本转换为 Word 文档，"
            "优先保留表格、LaTeX 数学公式、代码块和结构化标题。\n\n"
            "技术栈：tkinter + pypandoc + Pandoc",
        )

    def _persist_settings(self) -> None:
        self.settings["open_file_after_export"] = self.open_file_var.get()
        self.settings["open_folder_after_export"] = self.open_folder_var.get()
        self.settings["window_geometry"] = self.root.geometry()
        save_settings(self.settings)

    def on_close(self) -> None:
        if self.is_busy:
            confirmed = messagebox.askyesno(
                "正在转换",
                "当前仍在转换中，关闭窗口可能会中断本次导出。是否仍然退出？",
            )
            if not confirmed:
                return

        self._persist_settings()
        self.root.destroy()


def main() -> None:
    ensure_windows_dpi_awareness()
    root = tk.Tk()
    if PYPANDOC_IMPORT_ERROR is not None:
        root.withdraw()
        messagebox.showerror(
            "缺少依赖",
            "当前环境未安装 pypandoc。\n\n"
            "请先执行：pip install pypandoc\n"
            "如果你要打包，请同时安装：pip install pyinstaller",
        )
        root.destroy()
        return

    CCM2WApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
