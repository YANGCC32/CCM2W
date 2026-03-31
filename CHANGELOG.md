# Changelog

All notable changes to this project will be documented in this file.

The format is inspired by Keep a Changelog.

## [1.2.1] - 2026-03-31

### Changed

- Removed the content-based rename module and switched the default export naming strategy to timestamp-based filenames.
- Kept manual filename editing in the UI while simplifying the export naming flow.

### Fixed

- Avoided unstable filename generation caused by Markdown title parsing and special characters.

## [1.2.0] - 2026-03-31

### Added

- Refined the desktop UI with toolbar actions, menu entries, shortcut keys, status feedback, and export preferences.
- Added application icon assets and Windows version metadata.
- Added a release-oriented PyInstaller spec and build script.
- Added release notes for distribution.

### Changed

- Improved the general export workflow and user interaction around saving `.docx` files.

## [1.0.0] - 2026-03-31

### Added

- Initial Windows desktop application based on `tkinter`.
- Markdown to Word conversion using `pypandoc` and Pandoc.
- Support for tables, headings, code blocks, LaTeX math, and common Markdown formatting.
- Automatic Pandoc download fallback and standalone packaging support.
