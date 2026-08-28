import argparse
import os
import re
import subprocess
import sys
import webbrowser


# --- Try loading Tkinter for GUI Mode ---
HAS_TKINTER = True
TKINTER_ERROR = None
try:
    import tkinter as tk
    from tkinter import colorchooser, filedialog, messagebox, ttk
except Exception as e:
    HAS_TKINTER = False
    TKINTER_ERROR = e

# --- Try loading TkinterDnD2 for Drag & Drop support ---
HAS_DND = False
if HAS_TKINTER:
    try:
        from tkinterdnd2 import DND_FILES, TkinterDnD
        HAS_DND = True
    except ImportError:
        HAS_DND = False

# --- Try loading Arabic Reshaper & BiDi for Tkinter RTL rendering on Linux/Windows ---
HAS_RESHAPER = True
try:
    import arabic_reshaper
    from bidi.algorithm import get_display
except ImportError:
    HAS_RESHAPER = False


def reshape_bidi(text):
    """Reshapes Persian/Arabic text for Tkinter display on systems without native HarfBuzz shaping (e.g. Linux/Windows).
    On macOS (darwin), native CoreText already shapes RTL text automatically.
    """
    if not text or sys.platform == "darwin" or not HAS_RESHAPER:
        return text
    try:
        if re.search(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]", text):
            lines = text.split("\n")
            reshaped_lines = [get_display(arabic_reshaper.reshape(line)) for line in lines]
            return "\n".join(reshaped_lines)
    except Exception:
        return text
    return text



# --- Unicode BiDi Controls ---
RLI = "\u2067"  # Right-to-Left Isolate
LRI = "\u2066"  # Left-to-Right Isolate
PDI = "\u2069"  # Pop Directional Isolate
ENGLISH_PATTERN = re.compile(r"([a-zA-Z0-9\s\-_:\.]+[a-zA-Z0-9])")



def hex_to_ass_color(hex_color, alpha="00"):
    """Converts HTML hex color (#RRGGBB) to ASS color format (&HAABBGGRR)."""
    if not hex_color:
        return f"&H{alpha}FFFFFF"
    hex_color = hex_color.lstrip("#")
    if len(hex_color) == 6:
        r, g, b = hex_color[0:2], hex_color[2:4], hex_color[4:6]
        return f"&H{alpha}{b}{g}{r}".upper()
    return f"&H{alpha}FFFFFF"


def fix_srt_bidi(input_path, output_path):
    """Fixes RTL/LTR bidirectional display issues in SRT subtitles."""
    with open(input_path, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()

    fixed_lines = []
    for line in lines:
        stripped = line.strip()

        # Keep blank lines, index numbers, or timestamp lines unchanged
        if not stripped or stripped.isdigit() or "-->" in stripped:
            fixed_lines.append(line)
        else:
            # 1. Isolate English/numeric fragments with LRI
            fixed_line = ENGLISH_PATTERN.sub(rf"{LRI}\1{PDI}", stripped)

            # 2. Wrap entire line in RLI to force RTL base direction
            fixed_line = f"{RLI}{fixed_line}{PDI}\n"

            fixed_lines.append(fixed_line)

    with open(output_path, "w", encoding="utf-8-sig") as f:
        f.writelines(fixed_lines)


def get_default_style_config():
    return {
        "fontname": "Vazirmatn",
        "ffmpeg_fontsize": 24,
        "ass_fontsize": 48,
        "primary_colour": "&H0000FFFF",  # Yellow
        "outline_colour": "&H00000000",  # Black
        "back_colour": "&H80000000",     # Translucent Black
        "border_style": 1,
        "outline": 2,
        "shadow": 1,
        "alignment": 2,
        "margin_v": 30,
        "margin_l": 50,
        "margin_r": 50,
    }


def convert_srt_to_ass(input_srt, output_ass, style_config=None):
    """Converts SRT subtitles to ASS format with BiDi fixes and custom styling."""
    if style_config is None:
        style_config = get_default_style_config()

    ass_header = f"""[Script Info]
ScriptType: v4.00+
Approximated Transaction Time: 0
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{style_config['fontname']},{style_config['ass_fontsize']},{style_config['primary_colour']},&H000000FF,{style_config['outline_colour']},{style_config['back_colour']},0,0,0,0,100,100,0,0,{style_config['border_style']},{style_config['outline']},{style_config['shadow']},{style_config['alignment']},{style_config['margin_l']},{style_config['margin_r']},{style_config['margin_v']},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    def srt_time_to_ass(srt_time):
        srt_time = srt_time.strip().replace(",", ".")
        parts = srt_time.split(":")
        if len(parts) == 3:
            h = int(parts[0])
            m = parts[1]
            sec_parts = parts[2].split(".")
            s = sec_parts[0]
            ms = sec_parts[1] if len(sec_parts) > 1 else "000"
            cs = ms[:2].ljust(2, "0")
            return f"{h}:{m}:{s}.{cs}"
        return srt_time

    with open(input_srt, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    blocks = content.replace("\r\n", "\n").strip().split("\n\n")
    ass_lines = [ass_header]

    for block in blocks:
        lines = [line.strip() for line in block.strip().split("\n") if line.strip()]
        time_idx = -1
        for idx, l in enumerate(lines):
            if "-->" in l:
                time_idx = idx
                break

        if time_idx != -1 and time_idx + 1 < len(lines):
            times = lines[time_idx].split(" --> ")
            if len(times) == 2:
                start = srt_time_to_ass(times[0])
                end = srt_time_to_ass(times[1])

                text_lines = lines[time_idx + 1 :]
                processed_text = []
                for t in text_lines:
                    t_fixed = ENGLISH_PATTERN.sub(rf"{LRI}\1{PDI}", t)
                    t_fixed = f"{RLI}{t_fixed}{PDI}"
                    processed_text.append(t_fixed)

                dialogue_text = r"\N".join(processed_text)
                ass_lines.append(
                    f"Dialogue: 0,{start},{end},Default,,0,0,0,,{dialogue_text}\n"
                )

    with open(output_ass, "w", encoding="utf-8-sig") as f:
        f.writelines(ass_lines)


def ensure_single_extension(filepath, target_ext):
    """Ensures filepath ends with target_ext exactly once, preventing double extensions like .ass.ass."""
    if not filepath:
        return filepath
    target_ext = "." + target_ext.lstrip(".")
    while filepath.lower().endswith(target_ext.lower() + target_ext.lower()):
        filepath = filepath[:-len(target_ext)]
    if not filepath.lower().endswith(target_ext.lower()):
        filepath += target_ext
    return filepath


def format_path_display(path, max_len=30):
    """Shortens long file paths for display so they fit inside UI frames cleanly."""
    if not path:
        return ""
    path = str(path).strip()
    if len(path) <= max_len:
        return path
    filename = os.path.basename(path)
    if len(filename) >= max_len - 4:
        return "..." + filename[-(max_len - 4):]
    dir_name = os.path.dirname(path)
    avail = max_len - len(filename) - 4
    return f"{dir_name[:avail]}.../{filename}"


# --- CLI Execution Mode ---

def run_cli(args):
    """Executes subtitle fixing, ASS conversion, or video burn-in via CLI without GUI."""
    if not args.srt:
        print("Error: Input SRT file (--srt) is required in CLI mode.")
        sys.exit(1)

    if not os.path.exists(args.srt):
        print(f"Error: Input SRT file '{args.srt}' does not exist.")
        sys.exit(1)

    align_cli_map = {
        "2": 2, "bottom-center": 2, "bottom_center": 2,
        "8": 8, "top-center": 8, "top_center": 8,
        "1": 1, "bottom-left": 1, "bottom_left": 1,
        "3": 3, "bottom-right": 3, "bottom_right": 3,
    }
    alignment = align_cli_map.get(str(args.align).lower(), 2)

    border_style = 3 if str(args.style_type).lower() in ["3", "box"] else 1
    bg_alpha = "80" if border_style == 3 else "99"

    if border_style == 3:
        box_ass = hex_to_ass_color(args.box_color, "80")
        outline_color_ass = box_ass
        back_color_ass = box_ass
    else:
        outline_color_ass = hex_to_ass_color(args.outline_color, "00")
        back_color_ass = hex_to_ass_color(args.box_color, bg_alpha)

    style_config = {
        "fontname": args.font or "Vazirmatn",
        "ffmpeg_fontsize": args.size,
        "ass_fontsize": args.size * 2,
        "primary_colour": hex_to_ass_color(args.text_color, "00"),
        "outline_colour": outline_color_ass,
        "back_colour": back_color_ass,
        "border_style": border_style,
        "outline": args.outline_width,
        "shadow": args.shadow,
        "alignment": alignment,
        "margin_v": args.margin_v,
        "margin_l": args.margin_lr,
        "margin_r": args.margin_lr,
    }

    if args.ass:
        base_s = os.path.splitext(args.srt)[0]
        out_ass = args.output or (base_s + "_fixed.ass")
        out_ass = ensure_single_extension(out_ass, ".ass")
        print(f"Converting '{args.srt}' -> '{out_ass}' (ASS format)...")
        convert_srt_to_ass(args.srt, out_ass, style_config=style_config)
        print(f"✅ Saved ASS Subtitle: {out_ass}")

    elif args.burn:
        if not args.video or not os.path.exists(args.video):
            print("Error: Input video file (--video) is required for video burn-in.")
            sys.exit(1)

        fixed_srt = os.path.join(os.path.dirname(args.srt), "fixed_bidi.srt")
        out_video = args.output or os.path.join(os.path.dirname(args.video), "output_burned.mp4")

        print(f"Fixing SRT subtitle '{args.srt}'...")
        fix_srt_bidi(args.srt, fixed_srt)

        force_style_str = (
            f"Fontname={style_config['fontname']},"
            f"FontSize={style_config['ffmpeg_fontsize']},"
            f"Alignment={style_config['alignment']},"
            f"PrimaryColour={style_config['primary_colour']},"
            f"OutlineColour={style_config['outline_colour']},"
            f"BackColour={style_config['back_colour']},"
            f"BorderStyle={style_config['border_style']},"
            f"Outline={style_config['outline']},"
            f"Shadow={style_config['shadow']},"
            f"MarginL={style_config['margin_l']},"
            f"MarginR={style_config['margin_r']},"
            f"MarginV={style_config['margin_v']}"
        )

        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            args.video,
            "-vf",
            f"subtitles='{fixed_srt}':force_style='{force_style_str}'",
            "-c:v",
            "libx264",
            "-crf",
            "20",
            "-c:a",
            "copy",
            out_video,
        ]

        print(f"Burning subtitles into '{args.video}' via FFmpeg...")
        subprocess.run(cmd, check=True)
        print(f"✅ Saved Output Video: {out_video}")

    else:  # Default CLI action: Fix SRT
        base_s = os.path.splitext(args.srt)[0]
        out_srt = args.output or (base_s + "_fixed.srt")
        out_srt = ensure_single_extension(out_srt, ".srt")
        print(f"Fixing SRT subtitle '{args.srt}' -> '{out_srt}'...")
        fix_srt_bidi(args.srt, out_srt)
        print(f"✅ Saved Fixed SRT: {out_srt}")


# --- Bilingual Help Data & GUI Modal ---

HELP_CONTENT = {
    "fa": {
        "title": "راهنمای کاربر / Help Guide",
        "btn_browser": "🌐 مشاهده کامل در مرورگر",
        "btn_lang": "English 🇬🇧",
        "tabs": [
            ("۱. اصلاح زیرنویس", "sec1"),
            ("۲. تبدیل ASS", "sec2"),
            ("۳. چسباندن به ویدیو", "sec3"),
            ("۴. پیش‌نیازها و عیب‌یابی", "sec4"),
        ],
        "sec1": """🎬 ۱. اصلاح زیرنویس فارسی (Fix SRT)

• مشکل: در پلیرها و تلویزیون‌ها، زیرنویس‌های فارسیِ مخلوط با انگلیسی یا اعداد دچار جابه‌جایی علائم نگارشی (نقطه، علامت سوال، پرانتز) یا معکوس شدن عبارات عددی و انگلیسی می‌شوند.

• راه حل ابزار: تزریق کاراکترهای ایزوله‌سازی جهت‌نمای یونیکد (BiDi Isolation Controls مانند RLI و LRI) جهت نگه‌داشتن متن اصلی به صورت راست‌به‌چپ (RTL).

• روش استفاده:
 1. فایل SRT را انتخاب کرده یا آن را کشیده و روی برنامه رها کنید (Drag & Drop).
 2. روی دکمه "Fix SRT" کلیک کنید.
 3. فایل اصلاح‌شده با نام _fixed.srt ذخیره می‌شود.""",

        "sec2": """🎨 ۲. تبدیل به فرمت ASS و استایل‌دهی (Export ASS)

• فرمت Advanced SubStation Alpha (.ass) امکان تنظیم دقیق فونت، رنگ، حاشیه و کادر پیش‌زمینه را فراهم می‌سازد.

• تنظیمات قابل تغییر:
 - Font Name: نام فونت سیستم (پیش‌فرض: Vazirmatn)
 - Font Size: اندازه قلم زیرنویس
 - Position: موقعیت قرارگیری (پایین-وسط، بالا-وسط و ...)
 - Style Type:
     • Outline: مرز دور حروف و سایه (Shadow)
     • Box: کادر پیش‌زمینه متمایز با تنظیم رنگ و شفافیت
 - Margins: حاشیه عمودی (V) و جانبی (L/R)

• روش استفاده: تنظیمات را اعمال کنید، پیش‌نمایش را بررسی کرده و روی "Export ASS" کلیک کنید.""",

        "sec3": """🔥 ۳. چسباندن زیرنویس به ویدیو (Burn-in Video)

• برای حک کردن دائم زیرنویس روی ویدیو (قابل پخش در همه تلویزیون‌ها و دستگاه‌ها بدون نیاز به فایل زیرنویس جداگانه):

• مراحل:
 1. فایل SRT را در بخش فایل‌ها انتخاب کنید.
 2. فایل ویدیویی (.mp4, .mkv, .avi و ...) را انتخاب یا Drag & Drop کنید.
 3. استایل و فونت دلخواه را تنظیم کنید.
 4. روی دکمه "Burn-in Video" کلیک کنید.

• نکته مهم: این بخش نیازمند نصب ابزار FFmpeg در سیستم است.""",

        "sec4": """🛠 ۴. پیش‌نیازها و عیب‌یابی (Troubleshooting)

۱. نصب FFmpeg:
 - ویندوز: اجرای winget install FFmpeg در ترمینال یا دانلود از ffmpeg.org
 - مک: اجرای brew install ffmpeg در ترمینال
 - لینوکس: اجرای sudo apt install ffmpeg

۲. فونت پیشنهادی:
 - نصب فونت Vazirmatn (وزیرمتن) برای بهترین کیفیت و زیبایی زیرنویس فارسی پیشنهاد می‌شود.

۳. دستورات CLI (خط فرمان):
 - اصلاح زیرنویس: python3 main.py --srt sub.srt --fix-srt
 - تبدیل به ASS: python3 main.py --srt sub.srt --ass --font Vazirmatn
 - چسباندن به ویدیو: python3 main.py --srt sub.srt --video input.mp4 --burn"""
    },
    "en": {
        "title": "User Guide / راهنمای کاربر",
        "btn_browser": "🌐 Open Full Guide in Browser",
        "btn_lang": "فارسی 🇮🇷",
        "tabs": [
            ("1. Fix SRT", "sec1"),
            ("2. Convert ASS", "sec2"),
            ("3. Burn-in Video", "sec3"),
            ("4. Troubleshooting", "sec4"),
        ],
        "sec1": """🎬 1. Fix Persian Subtitles (Fix SRT)

• Problem: On media players and TVs, Persian subtitles containing English words or numbers often have misplaced punctuation (periods, question marks, brackets) or reversed phrases.

• Solution: BiDi Unicode Isolation Controls (RLI & LRI) force the text into a clean Right-to-Left (RTL) baseline while preserving English/numeric alignment.

• Usage:
 1. Select or Drag & Drop your .srt file.
 2. Click "Fix SRT".
 3. Output is saved with _fixed.srt suffix.""",

        "sec2": """🎨 2. Convert to ASS & Styling (Export ASS)

• ASS format allows full customization of fonts, colors, outlines, and background box styles.

• Available Settings:
 - Font Name: System font name (Default: Vazirmatn)
 - Font Size: Subtitle font size
 - Position: Placement on screen (Bottom Center, Top Center, etc.)
 - Style Type:
     • Outline: Border outline and shadow
     • Box: Solid background box with custom opacity
 - Margins: Vertical margin (V) & Side margins (L/R)

• Usage: Adjust settings, view live preview, and click "Export ASS".""",

        "sec3": """🔥 3. Subtitle Video Burn-in (Burn-in Video)

• Permanently hardcodes subtitles onto video files for playback on any TV or device:

• Steps:
 1. Select the SRT file.
 2. Select or Drag & Drop the Video file (.mp4, .mkv, .avi, etc.).
 3. Configure subtitle style and font.
 4. Click "Burn-in Video".

• Note: Requires FFmpeg installed on your system.""",

        "sec4": """🛠 4. Prerequisites & Troubleshooting

1. Installing FFmpeg:
 - Windows: Run `winget install FFmpeg` in CMD or download from ffmpeg.org
 - macOS: Run `brew install ffmpeg` in Terminal
 - Linux: Run `sudo apt install ffmpeg`

2. Recommended Font:
 - Installing **Vazirmatn** font is recommended for optimal Persian rendering.

3. CLI Commands:
 - Fix Subtitle: python3 main.py --srt sub.srt --fix-srt
 - Convert ASS: python3 main.py --srt sub.srt --ass --font Vazirmatn
 - Burn Video: python3 main.py --srt sub.srt --video input.mp4 --burn"""
    }
}


def open_help_window(parent):
    help_win = tk.Toplevel(parent)
    help_win.title(reshape_bidi("Persian SRT Fixer - User Guide / راهنمای کاربر"))
    help_win.geometry("640x530")
    help_win.minsize(580, 480)

    current_lang = ["fa"]

    header_frame = tk.Frame(help_win, bg="#1E1E1E", padx=10, pady=8)
    header_frame.pack(fill="x")

    lbl_title = tk.Label(
        header_frame,
        text=HELP_CONTENT["fa"]["title"],
        font=("Vazirmatn", 11, "bold") if sys.platform != "win32" else ("Tahoma", 10, "bold"),
        fg="#38BDF8",
        bg="#1E1E1E"
    )
    lbl_title.pack(side="left", padx=5)

    def open_browser_guide():
        html_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "help_guide.html")
        if os.path.exists(html_path):
            webbrowser.open_new_tab(f"file://{html_path}")
        else:
            messagebox.showerror("Error", "help_guide.html not found.")

    btn_browser = tk.Button(
        header_frame,
        text=HELP_CONTENT["fa"]["btn_browser"],
        command=open_browser_guide,
        fg="#111111",
        font=("Tahoma", 9, "bold"),
        cursor="hand2",
        padx=8,
        pady=2
    )
    btn_browser.pack(side="right", padx=5)


    btn_lang = tk.Button(
        header_frame,
        text=HELP_CONTENT["fa"]["btn_lang"],
        fg="#111111",
        font=("Tahoma", 9, "bold"),
        cursor="hand2",
        padx=6,
        pady=2
    )
    btn_lang.pack(side="right", padx=5)


    notebook = ttk.Notebook(help_win)
    notebook.pack(fill="both", expand=True, padx=10, pady=10)

    tab_texts = {}
    for key in ["sec1", "sec2", "sec3", "sec4"]:
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="")

        txt_box = tk.Text(
            frame,
            wrap="word",
            font=("Vazirmatn", 10) if sys.platform != "win32" else ("Tahoma", 10),
            padx=12,
            pady=12,
            relief="flat",
            highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=txt_box.yview)
        txt_box.configure(yscrollcommand=scrollbar.set)

        txt_box.tag_configure("align_right", justify="right")
        txt_box.tag_configure("align_left", justify="left")

        scrollbar.pack(side="right", fill="y")
        txt_box.pack(side="left", fill="both", expand=True)
        tab_texts[key] = txt_box

    def refresh_language():
        lang = current_lang[0]
        data = HELP_CONTENT[lang]
        lbl_title.config(text=reshape_bidi(data["title"]))
        btn_browser.config(text=reshape_bidi(data["btn_browser"]))
        btn_lang.config(text=reshape_bidi(data["btn_lang"]))

        align_tag = "align_right" if lang == "fa" else "align_left"

        for idx, (tab_label, sec_key) in enumerate(data["tabs"]):
            notebook.tab(idx, text=reshape_bidi(tab_label))
            txt = tab_texts[sec_key]
            txt.config(state="normal")
            txt.delete("1.0", "end")
            txt.insert("1.0", reshape_bidi(data[sec_key]))
            txt.tag_add(align_tag, "1.0", "end")
            txt.config(state="disabled")


    def toggle_lang():
        current_lang[0] = "en" if current_lang[0] == "fa" else "fa"
        refresh_language()

    btn_lang.config(command=toggle_lang)
    refresh_language()



# --- GUI Execution Mode ---

def run_gui():

    if not HAS_TKINTER:
        print("Error: Tkinter module is not available in this Python environment.")
        print(f"Details: {TKINTER_ERROR}")
        print("Please run in CLI mode using --srt parameter, or install Tkinter.")
        sys.exit(1)

    align_map = {
        "Bottom Center": 2,
        "Top Center": 8,
        "Bottom Left": 1,
        "Bottom Right": 3,
    }

    def parse_dropped_file(data_str):
        if not data_str:
            return ""
        data_str = data_str.strip()
        if data_str.startswith("{") and data_str.endswith("}"):
            data_str = data_str[1:-1]
        if "}\n{" in data_str:
            data_str = data_str.split("}\n{")[0]
        elif "} {" in data_str:
            data_str = data_str.split("} {")[0]
        return data_str.strip("{}'\"")

    def handle_file_drop(event):
        raw_path = parse_dropped_file(event.data)
        if not raw_path:
            return

        ext = os.path.splitext(raw_path)[1].lower()
        if ext == ".srt":
            srt_path_var.set(raw_path)
            status_label.config(text="Loaded SRT file via Drag & Drop", fg="green")
        elif ext in [".mp4", ".mkv", ".avi", ".mov", ".flv", ".webm", ".m4v"]:
            video_path_var.set(raw_path)
            status_label.config(text="Loaded Video file via Drag & Drop", fg="green")
        else:
            messagebox.showwarning(
                "Unsupported File",
                f"File '{os.path.basename(raw_path)}' is not a supported SRT or Video file.",
            )

    def handle_srt_drop(event):
        raw_path = parse_dropped_file(event.data)
        if raw_path:
            if raw_path.lower().endswith(".srt"):
                srt_path_var.set(raw_path)
                status_label.config(text="Loaded SRT file via Drag & Drop", fg="green")
            else:
                messagebox.showwarning("Invalid File", "Please drop a valid .srt file.")

    def handle_video_drop(event):
        raw_path = parse_dropped_file(event.data)
        if raw_path:
            if raw_path.lower().endswith((".mp4", ".mkv", ".avi", ".mov", ".flv", ".webm", ".m4v")):
                video_path_var.set(raw_path)
                status_label.config(text="Loaded Video file via Drag & Drop", fg="green")
            else:
                messagebox.showwarning("Invalid File", "Please drop a valid video file.")

    def get_current_style_config():
        font_name = style_font_var.get().strip() or "Vazirmatn"
        try:
            font_size = int(style_size_var.get())
        except ValueError:
            font_size = 24

        primary_hex = style_color_var.get()
        outline_hex = style_outline_var.get()
        back_hex = style_back_var.get()
        border_style = int(style_border_var.get())

        try:
            outline_w = int(style_outline_w_var.get())
        except ValueError:
            outline_w = 2

        try:
            shadow_w = int(style_shadow_w_var.get())
        except ValueError:
            shadow_w = 1

        try:
            margin_v = int(style_margin_v_var.get())
        except ValueError:
            margin_v = 30

        try:
            margin_lr = int(style_margin_lr_var.get())
        except ValueError:
            margin_lr = 50

        alignment = align_map.get(style_align_var.get(), 2)

        if border_style == 3:
            box_color_ass = hex_to_ass_color(back_hex, "80")
            outline_color_ass = box_color_ass
            back_color_ass = box_color_ass
        else:
            outline_color_ass = hex_to_ass_color(outline_hex, "00")
            back_color_ass = hex_to_ass_color(back_hex, "99")

        return {
            "fontname": font_name,
            "ffmpeg_fontsize": font_size,
            "ass_fontsize": font_size * 2,
            "primary_colour": hex_to_ass_color(primary_hex, "00"),
            "outline_colour": outline_color_ass,
            "back_colour": back_color_ass,
            "border_style": border_style,
            "outline": outline_w,
            "shadow": shadow_w,
            "alignment": alignment,
            "margin_v": margin_v,
            "margin_l": margin_lr,
            "margin_r": margin_lr,
        }

    def update_preview(*args):
        if "preview_canvas" not in globals():
            return

        preview_canvas.delete("all")

        cw = preview_canvas.winfo_width() or 500
        ch = preview_canvas.winfo_height() or 75
        cx, cy = cw / 2, ch / 2

        font_name = style_font_var.get().strip() or "Vazirmatn"
        try:
            raw_size = int(style_size_var.get())
            font_size = max(12, min(28, raw_size))
        except ValueError:
            font_size = 18

        text_color = style_color_var.get() or "#FFFF00"
        outline_color = style_outline_var.get() or "#000000"
        box_color = style_back_var.get() or "#000000"
        border_style = int(style_border_var.get())

        try:
            outline_w = max(0, min(6, int(style_outline_w_var.get())))
        except ValueError:
            outline_w = 2

        try:
            shadow_w = max(0, min(6, int(style_shadow_w_var.get())))
        except ValueError:
            shadow_w = 1

        sample_text = "Sample Subtitle Text 123"
        font_tuple = (font_name, font_size, "bold")

        if border_style == 3:
            txt_id = preview_canvas.create_text(cx, cy, text=sample_text, font=font_tuple, fill=text_color)
            bbox = preview_canvas.bbox(txt_id)
            if bbox:
                pad = 6
                bg_rect = preview_canvas.create_rectangle(
                    bbox[0] - pad, bbox[1] - pad, bbox[2] + pad, bbox[3] + pad,
                    fill=box_color, outline=""
                )
                preview_canvas.tag_lower(bg_rect, txt_id)
        else:
            if shadow_w > 0:
                for s in range(1, shadow_w + 1):
                    preview_canvas.create_text(cx + s, cy + s, text=sample_text, font=font_tuple, fill=outline_color)

            if outline_w > 0:
                for dx in range(-outline_w, outline_w + 1):
                    for dy in range(-outline_w, outline_w + 1):
                        if dx != 0 or dy != 0:
                            preview_canvas.create_text(cx + dx, cy + dy, text=sample_text, font=font_tuple, fill=outline_color)

            preview_canvas.create_text(cx, cy, text=sample_text, font=font_tuple, fill=text_color)

    def pick_color(var_to_update, color_box, title):
        current = var_to_update.get()
        color = colorchooser.askcolor(initialcolor=current, title=title)
        if color and color[1]:
            hex_val = color[1].upper()
            var_to_update.set(hex_val)
            color_box.config(bg=hex_val)
            update_preview()

    def create_color_picker(parent, var_to_update, title):
        frame = tk.Frame(parent)
        color_box = tk.Label(
            frame,
            text="   ",
            bg=var_to_update.get(),
            relief="solid",
            bd=1,
            width=3,
            cursor="hand2",
        )
        color_box.pack(side="left", padx=2)

        hex_label = tk.Label(
            frame,
            textvariable=var_to_update,
            font=("Consolas", 8),
            width=8,
            anchor="w",
            cursor="hand2",
        )
        hex_label.pack(side="left", padx=2)

        color_box.bind("<Button-1>", lambda e: pick_color(var_to_update, color_box, title))
        hex_label.bind("<Button-1>", lambda e: pick_color(var_to_update, color_box, title))

        return frame

    def process_fix_srt_only():
        srt_file = srt_path_var.get()
        if not srt_file:
            messagebox.showerror("Error", "Please select an SRT file first.")
            return

        base_name = os.path.splitext(os.path.basename(srt_file))[0]
        if base_name.lower().endswith(".srt"):
            base_name = base_name[:-4]

        output_srt = filedialog.asksaveasfilename(
            title="Save Fixed SRT As",
            defaultextension=".srt",
            filetypes=[("SRT files", "*.srt")],
            initialfile=f"{base_name}_fixed",
            initialdir=os.path.dirname(srt_file),
        )
        if not output_srt:
            return

        output_srt = ensure_single_extension(output_srt, ".srt")

        try:
            status_label.config(text="Fixing SRT subtitle...", fg="blue")
            root.update()
            fix_srt_bidi(srt_file, output_srt)
            status_label.config(text="SRT fixed successfully!", fg="green")
            messagebox.showinfo("Success", f"Fixed SRT saved:\n\n{output_srt}")
        except Exception as e:
            status_label.config(text="Error fixing SRT!", fg="red")
            messagebox.showerror("Error", str(e))

    def process_export_ass_only():
        srt_file = srt_path_var.get()
        if not srt_file:
            messagebox.showerror("Error", "Please select an SRT file first.")
            return

        base_name = os.path.splitext(os.path.basename(srt_file))[0]
        if base_name.lower().endswith(".ass"):
            base_name = base_name[:-4]

        output_ass = filedialog.asksaveasfilename(
            title="Save ASS Subtitle As",
            defaultextension=".ass",
            filetypes=[("ASS Subtitle files", "*.ass")],
            initialfile=f"{base_name}_fixed",
            initialdir=os.path.dirname(srt_file),
        )
        if not output_ass:
            return

        output_ass = ensure_single_extension(output_ass, ".ass")

        try:
            status_label.config(text="Converting SRT to ASS...", fg="blue")
            root.update()
            style_config = get_current_style_config()
            convert_srt_to_ass(srt_file, output_ass, style_config=style_config)
            status_label.config(text="ASS conversion successful!", fg="green")
            messagebox.showinfo("Success", f"ASS Subtitle saved:\n\n{output_ass}")
        except Exception as e:
            status_label.config(text="Error converting to ASS!", fg="red")
            messagebox.showerror("Error", str(e))

    def process_video_burnin():
        srt_file = srt_path_var.get()
        video_file = video_path_var.get()

        if not srt_file or not video_file:
            messagebox.showerror("Error", "Please select both SRT and Video files.")
            return

        fixed_srt = os.path.join(os.path.dirname(srt_file), "fixed_bidi.srt")
        output_video = os.path.join(os.path.dirname(video_file), "output_burned.mp4")

        try:
            status_label.config(text="Fixing subtitle file...", fg="blue")
            root.update()
            fix_srt_bidi(srt_file, fixed_srt)

            status_label.config(text="Burning in subtitles with FFmpeg...", fg="blue")
            root.update()

            style_config = get_current_style_config()
            force_style_str = (
                f"Fontname={style_config['fontname']},"
                f"FontSize={style_config['ffmpeg_fontsize']},"
                f"Alignment={style_config['alignment']},"
                f"PrimaryColour={style_config['primary_colour']},"
                f"OutlineColour={style_config['outline_colour']},"
                f"BackColour={style_config['back_colour']},"
                f"BorderStyle={style_config['border_style']},"
                f"Outline={style_config['outline']},"
                f"Shadow={style_config['shadow']},"
                f"MarginL={style_config['margin_l']},"
                f"MarginR={style_config['margin_r']},"
                f"MarginV={style_config['margin_v']}"
            )

            cmd = [
                "ffmpeg",
                "-y",
                "-i",
                video_file,
                "-vf",
                f"subtitles='{fixed_srt}':force_style='{force_style_str}'",
                "-c:v",
                "libx264",
                "-crf",
                "20",
                "-c:a",
                "copy",
                output_video,
            ]

            subprocess.run(cmd, check=True)
            status_label.config(text="Operation completed successfully!", fg="green")
            messagebox.showinfo(
                "Success", f"Output video saved:\n\n{output_video}"
            )
        except Exception as e:
            status_label.config(text="Error performing operation!", fg="red")
            messagebox.showerror("Error", str(e))

    # --- Setup Window ---
    if HAS_DND:
        root = TkinterDnD.Tk()
    else:
        root = tk.Tk()

    root.title("Persian Subtitle Fixer & ASS Converter")
    root.geometry("600x670")
    root.minsize(580, 650)
    root.resizable(True, True)

    global srt_path_var, video_path_var, status_label, preview_canvas
    global style_font_var, style_size_var, style_color_var, style_outline_var, style_back_var
    global style_border_var, style_outline_w_var, style_shadow_w_var, style_align_var
    global style_margin_v_var, style_margin_lr_var

    srt_path_var = tk.StringVar()
    video_path_var = tk.StringVar()

    srt_display_var = tk.StringVar()
    video_display_var = tk.StringVar()

    srt_path_var.trace_add("write", lambda *a: srt_display_var.set(format_path_display(srt_path_var.get())))
    video_path_var.trace_add("write", lambda *a: video_display_var.set(format_path_display(video_path_var.get())))

    style_font_var = tk.StringVar(value="Vazirmatn")
    style_size_var = tk.IntVar(value=24)
    style_color_var = tk.StringVar(value="#FFFF00")
    style_outline_var = tk.StringVar(value="#000000")
    style_back_var = tk.StringVar(value="#000000")
    style_border_var = tk.IntVar(value=1)
    style_outline_w_var = tk.IntVar(value=2)
    style_shadow_w_var = tk.IntVar(value=1)
    style_align_var = tk.StringVar(value="Bottom Center")
    style_margin_v_var = tk.IntVar(value=30)
    style_margin_lr_var = tk.IntVar(value=50)

    # --- 1. File Selection Frame ---
    file_frame = tk.LabelFrame(root, text=" 1. Select Files (Drag & Drop Supported) ", padx=12, pady=8)
    file_frame.pack(fill="x", padx=15, pady=6)
    file_frame.grid_columnconfigure(2, weight=1)

    tk.Label(file_frame, text="SRT File:").grid(row=0, column=0, sticky="w", pady=4)
    btn_srt_browse = tk.Button(
        file_frame,
        text="Browse...",
        command=lambda: srt_path_var.set(
            filedialog.askopenfilename(filetypes=[("SRT files", "*.srt")])
        ),
    )
    btn_srt_browse.grid(row=0, column=1, padx=6, pady=4)

    lbl_srt = tk.Label(file_frame, textvariable=srt_display_var, fg="gray", anchor="w", width=30)
    lbl_srt.grid(row=0, column=2, sticky="ew", padx=6)

    tk.Label(file_frame, text="Video File:").grid(row=1, column=0, sticky="w", pady=4)
    btn_video_browse = tk.Button(
        file_frame,
        text="Browse...",
        command=lambda: video_path_var.set(
            filedialog.askopenfilename(filetypes=[("Video files", "*.mp4 *.mkv *.avi")])
        ),
    )
    btn_video_browse.grid(row=1, column=1, padx=6, pady=4)

    lbl_video = tk.Label(file_frame, textvariable=video_display_var, fg="gray", anchor="w", width=30)
    lbl_video.grid(row=1, column=2, sticky="ew", padx=6)

    if HAS_DND:
        root.drop_target_register(DND_FILES)
        root.dnd_bind("<<Drop>>", handle_file_drop)

        file_frame.drop_target_register(DND_FILES)
        file_frame.dnd_bind("<<Drop>>", handle_file_drop)

        lbl_srt.drop_target_register(DND_FILES)
        lbl_srt.dnd_bind("<<Drop>>", handle_srt_drop)

        lbl_video.drop_target_register(DND_FILES)
        lbl_video.dnd_bind("<<Drop>>", handle_video_drop)

    # --- 2. Subtitle Styling Frame ---
    style_frame = tk.LabelFrame(root, text=" 2. Subtitle Settings ", padx=12, pady=10)
    style_frame.pack(fill="x", padx=15, pady=6)

    style_frame.grid_columnconfigure(1, weight=1)
    style_frame.grid_columnconfigure(3, weight=1)

    # Row 0: Font Name (Left) | Font Size (Right)
    tk.Label(style_frame, text="Font Name:").grid(row=0, column=0, sticky="w", pady=6)
    font_entry = tk.Entry(style_frame, textvariable=style_font_var, width=13)
    font_entry.grid(row=0, column=1, sticky="w", padx=(4, 12), pady=6)

    tk.Label(style_frame, text="Font Size:").grid(row=0, column=2, sticky="w", pady=6)
    tk.Spinbox(style_frame, from_=10, to=72, textvariable=style_size_var, width=5).grid(
        row=0, column=3, sticky="w", padx=4, pady=6
    )

    # Row 1: Subtitle Position (Left) | Style Type (Right)
    tk.Label(style_frame, text="Position:").grid(row=1, column=0, sticky="w", pady=6)
    align_combo = ttk.Combobox(
        style_frame,
        textvariable=style_align_var,
        values=list(align_map.keys()),
        width=13,
        state="readonly",
    )
    align_combo.grid(row=1, column=1, sticky="w", padx=(4, 12), pady=6)

    tk.Label(style_frame, text="Style Type:").grid(row=1, column=2, sticky="w", pady=6)
    radio_frame = tk.Frame(style_frame)
    radio_frame.grid(row=1, column=3, sticky="w", pady=6)
    tk.Radiobutton(
        radio_frame, text="Outline", variable=style_border_var, value=1, command=update_preview
    ).pack(side="left")
    tk.Radiobutton(
        radio_frame, text="Box", variable=style_border_var, value=3, command=update_preview
    ).pack(side="left", padx=4)

    # Row 2: Text Color (Left) | Outline Color (Right)
    tk.Label(style_frame, text="Text Color:").grid(row=2, column=0, sticky="w", pady=6)
    create_color_picker(style_frame, style_color_var, "Choose Text Color").grid(
        row=2, column=1, sticky="w", padx=(4, 12), pady=6
    )

    tk.Label(style_frame, text="Outline Color:").grid(row=2, column=2, sticky="w", pady=6)
    create_color_picker(style_frame, style_outline_var, "Choose Outline Color").grid(
        row=2, column=3, sticky="w", padx=4, pady=6
    )

    # Row 3: Box Color (Left) | Thickness (Right)
    tk.Label(style_frame, text="Box Color:").grid(row=3, column=0, sticky="w", pady=6)
    create_color_picker(style_frame, style_back_var, "Choose Box Color").grid(
        row=3, column=1, sticky="w", padx=(4, 12), pady=6
    )

    tk.Label(style_frame, text="Outline / Shadow:").grid(row=3, column=2, sticky="w", pady=6)
    thickness_frame = tk.Frame(style_frame)
    thickness_frame.grid(row=3, column=3, sticky="w", pady=6)
    tk.Spinbox(thickness_frame, from_=0, to=8, textvariable=style_outline_w_var, width=3).pack(side="left")
    tk.Label(thickness_frame, text="/").pack(side="left", padx=3)
    tk.Spinbox(thickness_frame, from_=0, to=8, textvariable=style_shadow_w_var, width=3).pack(side="left")

    # Row 4: Margin Vertical (Left) | Margin Side (Right)
    tk.Label(style_frame, text="Margin Vertical (V):").grid(row=4, column=0, sticky="w", pady=6)
    tk.Spinbox(style_frame, from_=0, to=250, textvariable=style_margin_v_var, width=5).grid(
        row=4, column=1, sticky="w", padx=(4, 12), pady=6
    )

    tk.Label(style_frame, text="Margin Side (L/R):").grid(row=4, column=2, sticky="w", pady=6)
    tk.Spinbox(style_frame, from_=0, to=250, textvariable=style_margin_lr_var, width=5).grid(
        row=4, column=3, sticky="w", padx=4, pady=6
    )

    # --- 3. Live Subtitle Preview Frame ---
    preview_frame = tk.LabelFrame(root, text=" 3. Subtitle Live Preview ", padx=10, pady=8)
    preview_frame.pack(fill="x", padx=15, pady=6)

    preview_canvas = tk.Canvas(
        preview_frame, bg="#1E1E1E", height=75, highlightthickness=1, highlightbackground="#333333"
    )
    preview_canvas.pack(fill="x", expand=True)
    preview_canvas.bind("<Configure>", lambda e: update_preview())

    for var in (
        style_font_var,
        style_size_var,
        style_color_var,
        style_outline_var,
        style_back_var,
        style_border_var,
        style_outline_w_var,
        style_shadow_w_var,
        style_align_var,
        style_margin_v_var,
        style_margin_lr_var,
    ):
        var.trace_add("write", update_preview)

    align_combo.bind("<<ComboboxSelected>>", update_preview)

    # --- 4. Actions Frame ---
    actions_frame = tk.LabelFrame(root, text=" Actions ", padx=12, pady=10)
    actions_frame.pack(fill="x", padx=15, pady=8)

    tk.Button(
        actions_frame,
        text="Fix SRT",
        width=10,
        font=("Tahoma", 9, "bold"),
        command=process_fix_srt_only,
    ).pack(side="left", padx=4, expand=True)

    tk.Button(
        actions_frame,
        text="Export ASS",
        width=10,
        font=("Tahoma", 9, "bold"),
        command=process_export_ass_only,
    ).pack(side="left", padx=4, expand=True)

    tk.Button(
        actions_frame,
        text="Burn-in Video",
        width=11,
        font=("Tahoma", 9, "bold"),
        command=process_video_burnin,
    ).pack(side="left", padx=4, expand=True)

    tk.Button(
        actions_frame,
        text=reshape_bidi("Help / راهنما"),
        width=11,
        font=("Tahoma", 9, "bold"),
        command=lambda: open_help_window(root),
    ).pack(side="left", padx=4, expand=True)


    # --- 5. Status Label ---
    status_label = tk.Label(root, text="", font=("Tahoma", 9))
    status_label.pack(pady=6)

    root.after(100, update_preview)
    root.mainloop()


# --- Main Entry Point ---

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Persian Subtitle Fixer, ASS Converter & Video Burn-in Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  1. Fix Persian SRT subtitle BiDi direction:
     python3 main.py --srt input.srt --fix-srt

  2. Convert SRT to ASS format with custom font and styling:
     python3 main.py --srt input.srt --ass --font "Vazirmatn" --size 24 --text-color "#FFFF00" --margin-v 30

  3. Burn subtitles into MP4 video with opaque box background:
     python3 main.py --srt input.srt --video input.mp4 --burn --style-type box --box-color "#000000" --margin-v 20

  4. Launch GUI mode:
     python3 main.py --gui
        """,
    )

    parser.add_argument("--srt", type=str, help="Path to input SRT subtitle file")
    parser.add_argument("--video", type=str, help="Path to input video file (required for --burn)")
    parser.add_argument("--fix-srt", action="store_true", help="Fix RTL/LTR bidirectional display issues in SRT")
    parser.add_argument("--ass", action="store_true", help="Convert SRT subtitle to ASS format")
    parser.add_argument("--burn", action="store_true", help="Burn-in subtitle into video using FFmpeg")
    parser.add_argument("-o", "--output", type=str, help="Output file path (optional)")

    # Subtitle Style Parameters for CLI
    parser.add_argument("--font", type=str, default="Vazirmatn", help="Subtitle font name (default: Vazirmatn)")
    parser.add_argument("--size", type=int, default=24, help="Subtitle font size (default: 24)")
    parser.add_argument("--text-color", type=str, default="#FFFF00", help="Primary text color in Hex (default: #FFFF00)")
    parser.add_argument("--outline-color", type=str, default="#000000", help="Outline color in Hex (default: #000000)")
    parser.add_argument("--box-color", type=str, default="#000000", help="Box background color in Hex (default: #000000)")
    parser.add_argument("--style-type", type=str, default="outline", choices=["outline", "box", "1", "3"], help="Border style type (outline or box)")
    parser.add_argument("--outline-width", type=int, default=2, help="Outline border width (default: 2)")
    parser.add_argument("--shadow", type=int, default=1, help="Shadow size (default: 1)")
    parser.add_argument("--align", type=str, default="bottom-center", help="Position alignment (default: bottom-center)")
    parser.add_argument("--margin-v", type=int, default=30, help="Vertical margin from top/bottom screen edge (default: 30)")
    parser.add_argument("--margin-lr", type=int, default=50, help="Left/Right side margins (default: 50)")

    parser.add_argument("--gui", action="store_true", help="Force launch GUI mode")

    args = parser.parse_args()

    # Determine execution mode: CLI if flags are specified, otherwise GUI
    if args.srt or args.fix_srt or args.ass or args.burn:
        run_cli(args)
    elif args.gui or HAS_TKINTER:
        run_gui()
    else:
        parser.print_help()
