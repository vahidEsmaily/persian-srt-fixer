import os
import re
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox


def fix_srt_bidi(input_path, output_path):
    # کاراکترهای ایزوله‌سازی یونی‌کد (Unicode Formatting)
    RLI = "\u2067"  # Right-to-Left Isolate (اجبار جهت خط به راست‌به‌چپ)
    LRI = "\u2066"  # Left-to-Right Isolate (ایزوله کردن بخش انگلیسی)
    PDI = "\u2069"  # Pop Directional Isolate (بستن کپسول جهت)

    # الگوی تشخیص عبارات انگلیسی و اعداد
    english_pattern = re.compile(r"([a-zA-Z0-9\s\-_:\.]+[a-zA-Z0-9])")

    with open(input_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    fixed_lines = []
    for line in lines:
        stripped = line.strip()

        # خطوط خالی، شماره زیرنویس یا زمان‌بندی را دست‌نخورده بگذار
        if not stripped or stripped.isdigit() or "-->" in stripped:
            fixed_lines.append(line)
        else:
            # ۱. ایزوله کردن بخش‌های انگلیسی در کپسول LRI
            fixed_line = english_pattern.sub(rf"{LRI}\1{PDI}", stripped)

            # ۲. کل خط را در کپسول RLI قرار بده تا جهت پایه خط حتماً RTL شود (حتی اگر با انگلیسی شروع شود)
            fixed_line = f"{RLI}{fixed_line}{PDI}\n"

            fixed_lines.append(fixed_line)

    with open(output_path, "w", encoding="utf-8-sig") as f:
        f.writelines(fixed_lines)

def process_video():
    srt_file = srt_path_var.get()
    video_file = video_path_var.get()

    if not srt_file or not video_file:
        messagebox.showerror("خطا", "لطفاً هم فایل ویدیو و هم SRT را انتخاب کنید.")
        return

    fixed_srt = os.path.join(os.path.dirname(srt_file), "fixed_bidi.srt")
    output_video = os.path.join(os.path.dirname(video_file), "output_burned.mp4")

    try:
        status_label.config(text="در حال اصلاح فایل زیرنویس...", fg="blue")
        root.update()
        fix_srt_bidi(srt_file, fixed_srt)

        status_label.config(text="در حال Burn-in روی ویدیو با FFmpeg...", fg="blue")
        root.update()

        # اجرای دستور FFmpeg با تنظیم فونت استاندارد
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            video_file,
            "-vf",
            f"subtitles='{fixed_srt}':force_style='Fontname=Vazirmatn,FontSize=24,Alignment=2,PrimaryColour=&H0000FFFF,OutlineColour=&H00000000,BackColour=&H99000000,BorderStyle=1,Outline=2,Shadow=1,MarginL=50,MarginR=50,MarginV=10'",
            "-c:v",
            "libx264",
            "-crf",
            "20",
            "-c:a",
            "copy",
            output_video,
        ]

        subprocess.run(cmd, check=True)
        status_label.config(
            text="عملیات با موفقیت انجام شد!", fg="green"
        )
        messagebox.showinfo(
            "موفقیت", f"فایلهای خروجی ذخیره شدند:\n\nویدیو: {output_video}"
        )
    except Exception as e:
        status_label.config(text="خطا در انجام عملیات!", fg="red")
        messagebox.showerror("خطا", str(e))


# پنجره گرافیکی
root = tk.Tk()
root.title("اصلاح‌کننده زیرنویس فارسی و Burn-in")
root.geometry("500x250")

srt_path_var = tk.StringVar()
video_path_var = tk.StringVar()

# انتخاب فایل SRT
tk.Button(
    root,
    text="انتخاب فایل SRT",
    command=lambda: srt_path_var.set(
        filedialog.askopenfilename(filetypes=[("SRT files", "*.srt")])
    ),
).pack(pady=5)
tk.Label(root, textvariable=srt_path_var, fg="gray").pack()

# انتخاب ویدیو
tk.Button(
    root,
    text="انتخاب فایل ویدیو",
    command=lambda: video_path_var.set(
        filedialog.askopenfilename(filetypes=[("Video files", "*.mp4 *.mkv")])
    ),
).pack(pady=5)
tk.Label(root, textvariable=video_path_var, fg="gray").pack()

# دکمه شروع
tk.Button(
    root,
    text="اصلاح و Burn-in ویدیو",
    bg="#4CAF50",
    fg="white",
    font=("Tahoma", 10, "bold"),
    command=process_video,
).pack(pady=15)
status_label = tk.Label(root, text="")
status_label.pack()

root.mainloop()
