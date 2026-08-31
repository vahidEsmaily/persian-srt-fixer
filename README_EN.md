<p align="center">
  <img src="assets/icon.png" alt="Persian SRT Fixer Logo" width="120" height="120">
</p>

# Persian SRT Fixer & ASS Converter
**Persian Subtitle Fixer, ASS Converter & Video Hardsub Tool**

[فارسی](README.md) | **English**

---

A comprehensive, smart, and practical tool to fix Persian subtitle BiDi (Bidirectional / RTL) rendering issues involving English words and numbers, convert SRT subtitles to styled ASS format, and hardsub (burn-in) subtitles onto videos using FFmpeg. The application includes both a modern **Graphical User Interface (GUI)** with Drag & Drop support and a powerful **Command Line Interface (CLI)**.

<p align="center">
  <img src="assets/screenshots/gui_main.png" alt="Persian SRT Fixer GUI Overview" width="850">
</p>

---

## 🎯 Main Objectives

In Persian SRT subtitles, English words, numbers, and punctuation marks often get misplaced, reversed, or jumbled at the start or end of lines due to players' poor handling of mixed bidirectional (RTL/LTR) text.

**Key features and solutions provided by this project:**
1. **BiDi Direction Correction:** Isolates English words and numbers using standard Unicode directional formatting characters (`RLI`, `LRI`, `PDI`) so subtitles render properly in most modern players.
2. **SRT to ASS Conversion (Fixes VLC and player rendering quirks):** Some media players (such as VLC) may still fail to render fixed SRT files correctly. Outputting in Advanced SubStation Alpha (`.ass`) format resolves this completely, as ASS has its own standalone rendering specification that guarantees consistent display across all players, with full support for custom fonts, colors, outlines, background boxes, and alignment.
3. **Hardsub / Video Burn-in:** Burns formatted and corrected subtitles directly onto MP4/MKV videos with high quality using FFmpeg.

---

## 📦 Prerequisites & Installation

### 1. System Requirements
* **Python:** Version 3.8 or higher
* **FFmpeg (Optional - required only for video burning/hardsubbing):**
  * Linux (Ubuntu/Debian): `sudo apt install ffmpeg`
  * macOS (Homebrew): `brew install ffmpeg`
  * Windows: Download from the official FFmpeg website and add it to your system's PATH.

### 2. Install Python Dependencies

Clone the repository and install the required dependencies:

```bash
git clone https://github.com/your-username/persian-srt-fixer.git
cd persian-srt-fixer
pip install -r requirements.txt
```

> **Note for Linux users:** If `tkinter` is not installed with your Python distribution, run:
> ```bash
> sudo apt install python3-tk
> ```

---

## 🏗️ Project Architecture

The codebase is structured modularly for clean maintainability and extensibility:

- `core.py`: Core subtitle processing, BiDi correction logic, and ASS conversion functions.
- `cli.py`: Command-line argument parsing and CLI workflow execution.
- `gui.py`: Tkinter-based graphical user interface with live preview and Drag & Drop events.
- `help_dialog.py`: In-app bilingual (Persian/English) help modal and guide viewer.
- `help_guide.html`: Visual rich HTML user guide with full RTL/LTR support.
- `main.py`: Main application entry point and function re-exports.
- `test_core.py`: Unit test suite verifying core subtitle transformation routines.

### 🧪 Running Unit Tests

To verify that core subtitle parsing and BiDi correction functions operate correctly:

```bash
python3 -m unittest test_core.py
```

---

## 🖥️ Graphical User Interface (GUI Mode)

To launch the application in GUI mode, run:

```bash
python3 main.py
```
*(or `python3 main.py --gui`)*

<p align="center">
  <img src="assets/screenshots/gui_main.png" alt="Persian SRT Fixer Main Window" width="850">
</p>

### 🔍 GUI Controls and Sections Guide

| Section / Button | Description |
| :--- | :--- |
| **1. Select Files** | File selection zone. Fully supports **Drag & Drop** (drop `.srt` or video files directly onto the window). |
| **Browse (SRT)** | Choose the input `.srt` subtitle file. |
| **Browse (Video)** | Choose the input video file (`.mp4`, `.mkv`, `.avi`, etc.). |
| **2. Subtitle Settings** | Visual styling options applied to ASS exports and hardsubbed videos. |
| **Font Name** | Name of the font family (default: `Vazirmatn`). |
| **Font Size** | Font size for subtitle rendering. |
| **Position** | Subtitle screen placement (`Bottom Center`, `Top Center`, `Bottom Left`, `Bottom Right`). |
| **Style Type** | Border style: `Outline` (text border) or `Box` (rectangular background banner). |
| **Text Color** | Main subtitle text color (via color picker). |
| **Outline Color** | Outline border color. |
| **Box Color** | Background box color. |
| **Outline / Shadow** | Sliders / inputs for outline thickness (left) and shadow depth (right). |
| **3. Subtitle Live Preview** | Real-time live visual preview reflecting chosen font, color, border, and background settings on sample text. |
| **Fix SRT Button** | Corrects BiDi issues and saves a new `.srt` file. |
| **Export ASS Button** | Converts SRT to `.ass` applying all configured styles. |
| **Burn-in Video Button** | Burns corrected and styled subtitles directly onto the video using FFmpeg. |
| **Help Button** | Opens the interactive user guide with language switcher (Persian/English) and a button to launch the visual HTML guide (`help_guide.html`) in your browser. |

### 📖 In-App Help Window (Help Dialog)

Clicking the **Help** button in the graphical interface opens a bilingual modal:

<p align="center">
  <img src="assets/screenshots/gui_help.png" alt="In-App Help Dialog" width="750">
</p>

---

## 💻 Command Line Interface (CLI Mode)

The application can also be run entirely from the command line without launching the GUI—ideal for scripts, automation, and batch processing.

### ⚙️ CLI Options & Arguments

```text
--srt PATH           Input SRT subtitle file path (Required)
--video PATH         Input video file path (Required for --burn)
--fix-srt            Fix BiDi issues in SRT and save a new SRT file
--ass                Convert SRT to styled ASS format
--burn               Burn-in subtitles onto video (Requires FFmpeg)
-o, --output PATH    Custom output file path (Optional)

Style Options:
--font FONT_NAME     Font family name (Default: Vazirmatn)
--size SIZE          Font size (Default: 24)
--text-color HEX     Text color in Hex format (Default: #FFFF00)
--outline-color HEX  Outline color in Hex format (Default: #000000)
--box-color HEX      Background box color in Hex format (Default: #000000)
--style-type TYPE    Border style: outline or box (Default: outline)
--outline-width N    Outline thickness (Default: 2)
--shadow N           Shadow depth (Default: 1)
--align ALIGN        Screen alignment (bottom-center, top-center, bottom-left, bottom-right)
```

---

### 💡 CLI Usage Examples

#### 1. Fix BiDi alignment in an SRT file:
```bash
python3 main.py --srt input.srt --fix-srt
```
*(Saves the result as `input_fixed.srt`)*

#### 2. Convert SRT to ASS with custom font and colors:
```bash
python3 main.py --srt input.srt --ass --font "Vazirmatn" --size 28 --text-color "#FFFF00" --outline-color "#000000"
```

#### 3. Burn subtitles onto video with a solid black background box:
```bash
python3 main.py --srt input.srt --video movie.mp4 --burn --style-type box --box-color "#000000" --text-color "#FFFFFF"
```

#### 4. Specify a custom output path:
```bash
python3 main.py --srt input.srt --fix-srt -o /path/to/output_subtitle.srt
```

---

## 🔄 GUI vs. CLI Option Mapping

| Feature / Action | GUI Control | Corresponding CLI Option |
| :--- | :--- | :--- |
| Select SRT file | Browse button / Drag & Drop | `--srt path/to/file.srt` |
| Select Video file | Browse button / Drag & Drop | `--video path/to/video.mp4` |
| Fix SRT file | **Fix SRT** button | `--fix-srt` |
| Export ASS format | **Export ASS** button | `--ass` |
| Burn to video | **Burn-in Video** button | `--burn` |
| Font name | Font Name field | `--font "FontName"` |
| Font size | Font Size field | `--size 24` |
| Text color | Text Color picker | `--text-color "#HEX"` |
| Outline color | Outline Color picker | `--outline-color "#HEX"` |
| Box color | Box Color picker | `--box-color "#HEX"` |
| Border style | Outline / Box radio buttons | `--style-type outline` or `--style-type box` |
| Outline width / Shadow | Outline / Shadow fields | `--outline-width 2` / `--shadow 1` |
| Subtitle alignment | Position dropdown | `--align bottom-center` |

---

## 🛠️ Building Standalone Executables (PyInstaller)

To build a standalone executable that end users can run without installing Python, use **PyInstaller** on your target operating system.

> **Note:** PyInstaller builds executables for the operating system on which it is executed (e.g. building a Windows `.exe` must be done on Windows).

### 1. Install PyInstaller
```bash
pip install pyinstaller
```

### 2. Build Commands by Platform

#### 🪟 Windows
In Command Prompt or PowerShell:
```cmd
pyinstaller --noconfirm --onefile --windowed --collect-all tkinterdnd2 --name "persian-srt-fixer-win" main.py
```
*Output file: `dist/persian-srt-fixer-win.exe`*

#### 🍏 macOS
In Terminal:
```bash
pyinstaller --noconfirm --onefile --windowed --collect-all tkinterdnd2 --name "persian-srt-fixer-mac" main.py
```
*Output file: `dist/persian-srt-fixer-mac`*

#### 🐧 Linux (Ubuntu/Debian/...)
In Terminal:
```bash
# Ensure tkinter is installed
sudo apt install python3-tk

pyinstaller --noconfirm --onefile --windowed --collect-all tkinterdnd2 --name "persian-srt-fixer-linux" main.py
```
*Output file: `dist/persian-srt-fixer-linux`*

---

## 📜 License

This project is licensed under the MIT License.
