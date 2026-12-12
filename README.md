# File2MD 2.0

File2MD is a Windows desktop application that converts documents into Markdown. I built it to prepare structured text for AI tools and text-based workflows.

File conversion is local. The app does not upload document contents or send them to an AI service.

## Features

- Batch conversion and folder discovery with optional recursive scanning.
- Output folder selection and optional preservation of input folder structure.
- Configurable overwrite, skip, and unique-name behavior for existing Markdown files.
- Per-file status, batch progress, and cancellation of queued work.
- Drag and drop when available, with file and folder picker fallbacks.
- Command-line interface using the same conversion engine.
- Resizable Tkinter interface with persistent Light and Dark themes.
- File2MD Windows icon applied to the application window and executable.
- Arabic extraction regression cases for text-based EPUB and DOCX books.

## Supported input formats

The packaged build uses Microsoft MarkItDown 0.1.10 and discovers extensions from its installed converters. The detected set includes CSV, DOCX, EPUB, HTM/HTML, IPYNB, JPEG/JPG, JSON/JSONL, M4A, Markdown, MP3, MP4, MSG, PDF, PNG, PPTX, TEXT/TXT, WAV, XLS/XLSX, and ZIP.

An extension being detected does not guarantee every file can be converted. Results depend on the file and the parser available for that format. Some media formats require optional parsers that are not included in the Windows package. Generated `.md` files are excluded from folder discovery.

## Arabic and Unicode text

Markdown output is written as UTF-8 without a byte order mark. Regression tests check Arabic text and chapter order in text-based EPUB books, and Arabic text in DOCX files. File2MD does not intentionally reverse or transliterate Arabic text.

The interface is English-only; Arabic UI localization and a dedicated right-to-left interface are not included. PDF reading order, columns, complex tables, and mixed-direction content depend on the source file and parser and may not be preserved exactly.

## PDFs and scanned books

Searchable PDFs can be converted from their embedded text. Scanned or image-only PDFs contain no selectable text for this release to extract. To convert a scan, first run OCR with a separate local tool, include the required language data (Arabic books need Arabic OCR data), and save a searchable PDF.

OCR is not included in the File2MD 2.0 Windows installer.

## Install and use

Download the installer directly: [File2MD 2.0.0 for Windows](https://github.com/<OWNER>/<REPOSITORY>/releases/latest/download/File2MD-2.0.0-Setup.exe).

This direct download link works after you create a GitHub Release and attach `File2MD-2.0.0-Setup.exe` as a release asset. Replace `<OWNER>` and `<REPOSITORY>` in the link with your GitHub account and repository names. You can also browse the [GitHub Releases](https://github.com/<OWNER>/<REPOSITORY>/releases) page. The installer installs for the current Windows user and creates a Start menu shortcut. Python is not required on the user's computer.

From source, launch the GUI with:

```powershell
python main.py
```

Command-line examples:

```powershell
python cli.py --help
python cli.py document.pdf -o output
python cli.py documents/ -r -o markdown/
```

## Developer setup, tests, and build

Python 3.11 or newer is recommended. Install dependencies and run tests with:

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest tests -q
```

On Windows, `build.bat` selects Python 3.12 or 3.11, creates `.venv-build`, installs dependencies, runs tests, and builds the onedir application. The executable is created at `dist\File2MD\File2MD.exe`.

To create the Windows installer, install Inno Setup and compile the project script after building the onedir application:

```powershell
ISCC.exe File2MD-Setup.iss
```

The setup program is named `File2MD-2.0.0-Setup.exe`. The measured installer is about 60 MB; the installed onedir application is about 173 MiB. Sizes may change with dependency versions.

## Privacy

Document conversion runs locally. File2MD does not upload documents or send their contents to an AI or OCR service. The application has no telemetry. Opening an external project link is an explicit action and may use the network.

## Limitations and troubleshooting

- Scanned/image-only PDFs require OCR in a separate tool before conversion.
- PDF columns, complex layouts, formulas, slide styling, and some embedded objects may not map cleanly to Markdown.
- Password-protected or corrupted files may fail to convert.
- Drag and drop can be unavailable in some environments; use **Select Files** or **Select Folder**.
- The window can be resized, but very short windows do not have a scrollable layout; enlarge the window if controls are out of view.
- View the application log from **Help → View Log File**.

## Screenshots

No screenshots are included in the repository yet.

## Roadmap

Possible future work includes OCR integration, broader layout testing, Arabic UI improvements, and considering a web version. The web version is only a future idea; File2MD 2.0 is a Windows desktop application.

## Credits

- [Microsoft MarkItDown](https://github.com/microsoft/markitdown)
- [tkinterdnd2](https://github.com/pmgagnon/tkinterdnd2)
