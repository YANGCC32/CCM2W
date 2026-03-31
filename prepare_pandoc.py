"""
Prepare a local Pandoc binary for packaging.

Dependencies:
    pip install pypandoc

Usage:
    python prepare_pandoc.py
"""

from __future__ import annotations

from pathlib import Path

import pypandoc


def cleanup_installers(project_dir: Path) -> None:
    patterns = [
        "pandoc-*-windows-*.msi",
        "pandoc-*-windows-*.zip",
    ]
    for pattern in patterns:
        for installer in project_dir.glob(pattern):
            try:
                installer.unlink()
                print(f"Removed installer: {installer}")
            except OSError:
                print(f"Skipped cleanup: {installer}")


def main() -> None:
    project_dir = Path(__file__).resolve().parent
    target_dir = project_dir / "vendor" / "pandoc"
    target_dir.mkdir(parents=True, exist_ok=True)

    print(f"Downloading Pandoc to: {target_dir}")
    pypandoc.download_pandoc(targetfolder=str(target_dir))
    cleanup_installers(project_dir)
    print("Pandoc download completed.")


if __name__ == "__main__":
    main()
