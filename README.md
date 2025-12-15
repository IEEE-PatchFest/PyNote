# PyNote — A Beginner-Friendly Desktop Text Editor

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Status](https://img.shields.io/badge/status-active-success.svg)

**PyNote** is a lightweight, cross-platform desktop text editor built with **Python + Tkinter**. It's designed for college-level contributors: approachable for beginners, with room for intermediate and harder issues (syntax highlighting, plugin system, mini-map, markdown preview).

## 📌 Table of Contents

- [Overview](#pynote--a-beginner-friendly-desktop-text-editor)
- [Screenshots](#-screenshots)
- [Features](#-core-features-mvp)
- [Installation](#-quickstart)
- [Usage](#-basic-usage)
- [Project Structure](#-project-structure)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)
- [License](#-license)

## 📸 Screenshots

> Screenshots will be added as development progresses.

| Light Theme | Dark Theme |
|------------|------------|
| ![Light](docs/images/light-theme.png) | ![Dark](docs/images/dark-theme.png) |

| Editor | Status Bar |
|-------|------------|
| ![Editor](docs/images/editor.png) | ![Status](docs/images/statusbar.png) |


## 🎯 Project Goals

* Give new contributors immediate, visible wins (UI, theming, docs)
* Provide medium/hard tasks that teach useful skills (file I/O, tokenizers, UI architecture)
* Produce a usable editor students will be proud of

## ✨ Core Features (MVP)


* ✅ Open / Save / Save As
* ✅ Undo / Redo
* ✅ Line numbers
* ✅ Status bar showing line/column
* ✅ Basic keyboard shortcuts (Ctrl+S, Ctrl+O, Ctrl+Z)
* ✅ Light / Dark theme toggle
* ✅ Autosave (configurable)

## 🚀 Nice-to-Have Features (Stretch)

* Tabbed editing (multiple files)
* Find & Replace dialog
* Syntax highlighting for Python / JavaScript / HTML
* Settings saved to JSON
* Recent files list
* Markdown preview (split view)
* Plugin system (simple hook-based)
* Spell checking (integrate `pyspellchecker`)

## 📋 Quickstart

### Prerequisites

* Python 3.10+ (3.11 recommended)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/YOUR_ORG/PyNote.git
cd PyNote
```

2. Create virtual environment and install dependencies:
```bash
python -m venv .venv

# On Windows:
.venv\Scripts\activate

# On macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

3. Run the application:
```bash
python -m src.pynote.main
```

## 📁 Project Structure

```
PyNote/
PyNote/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   └── workflows/
├── docs/
│   ├── ROADMAP.md
│   ├── DESIGN.md
│   └── images/
├── src/
│   └── pynote/
│       ├── main.py
│       ├── editor.py
│       ├── ui.py
│       ├── themes.py
│       └── utils.py
├── tests/
├── examples/
├── CONTRIBUTING.md
├── LICENSE
└── README.md

```

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

* Look for issues labeled `good first issue` to get started
* Check the [ROADMAP.md](docs/ROADMAP.md) for project milestones
* All PRs should reference an issue

## 🗺️ Roadmap

See [docs/ROADMAP.md](docs/ROADMAP.md) for detailed milestones:

* `v0.1 - MVP` (Open/Save, menu, status bar, shortcuts)
* `v0.2 - UX` (themes, line numbers, autosave)
* `v0.3 - Power features` (tabs, find/replace, syntax highlighting)
* `v1.0 - Release` (stable, docs, tests)

## 🐛 Reporting Issues

Found a bug or have a feature request? Please use our [issue templates](.github/ISSUE_TEMPLATE/)!

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

**Happy Coding! 🎉**

