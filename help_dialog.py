import os
import sys
import webbrowser

from core import reshape_bidi

# --- Try loading Tkinter ---
HAS_TKINTER = True
try:
    import tkinter as tk
    from tkinter import messagebox, ttk
except Exception:
    HAS_TKINTER = False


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
    if not HAS_TKINTER:
        return

    help_win = tk.Toplevel(parent)
    help_win.title(reshape_bidi("Persian SRT Fixer - User Guide / راهنمای کاربر"))
    help_win.geometry("640x530")
    help_win.minsize(580, 480)

    # --- Setup Window Icon ---
    base_dir = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    for icon_file in ["assets/icon.png", "assets/icon.svg"]:
        icon_path = os.path.join(base_dir, icon_file)
        if os.path.exists(icon_path):
            try:
                app_icon = tk.PhotoImage(file=icon_path)
                help_win.iconphoto(True, app_icon)
                break
            except Exception:
                pass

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
        html_path = os.path.join(base_dir, "help_guide.html")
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
