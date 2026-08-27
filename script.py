import os
import re
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox

# --- Unicode BiDi Controls ---
RLI = "\u2067"  # Right-to-Left Isolate
LRI = "\u2066"  # Left-to-Right Isolate
PDI = "\u2069"  # Pop Directional Isolate
ENGLISH_PATTERN = re.compile(r"([a-zA-Z0-9\s\-_:\.]+[a-zA-Z0-9])")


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


def convert_srt_to_ass(input_srt, output_ass):
    """Converts SRT subtitles to ASS format with BiDi fixes and standard RTL styling."""
    ass_header = """[Script Info]
ScriptType: v4.00+
Approximated Transaction Time: 0
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,54,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,2,10,10,30,1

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


# --- GUI Event Handlers ---

def process_fix_srt_only():
    srt_file = srt_path_var.get()
    if not srt_file:
        messagebox.showerror("Error", "Please select an SRT file first.")
        return

    output_srt = filedialog.asksaveasfilename(
        title="Save Fixed SRT As",
        defaultextension=".srt",
        filetypes=[("SRT files", "*.srt")],
        initialfile="fixed_bidi.srt",
        initialdir=os.path.dirname(srt_file),
    )
    if not output_srt:
        return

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
    output_ass = filedialog.asksaveasfilename(
        title="Save ASS Subtitle As",
        defaultextension=".ass",
        filetypes=[("ASS Subtitle files", "*.ass")],
        initialfile=f"{base_name}_fixed.ass",
        initialdir=os.path.dirname(srt_file),
    )
    if not output_ass:
        return

    try:
        status_label.config(text="Converting SRT to ASS...", fg="blue")
        root.update()
        convert_srt_to_ass(srt_file, output_ass)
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

        # Run FFmpeg command with standard Persian font styling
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
        status_label.config(text="Operation completed successfully!", fg="green")
        messagebox.showinfo(
            "Success", f"Output video saved:\n\n{output_video}"
        )
    except Exception as e:
        status_label.config(text="Error performing operation!", fg="red")
        messagebox.showerror("Error", str(e))


# --- GUI Setup ---
root = tk.Tk()
root.title("Persian Subtitle Fixer & ASS Converter")
root.geometry("540x320")
root.resizable(False, False)

srt_path_var = tk.StringVar()
video_path_var = tk.StringVar()

# SRT File Selection Frame
srt_frame = tk.LabelFrame(root, text=" 1. Select SRT Subtitle ", padx=10, pady=5)
srt_frame.pack(fill="x", padx=15, pady=8)

tk.Button(
    srt_frame,
    text="Browse SRT...",
    command=lambda: srt_path_var.set(
        filedialog.askopenfilename(filetypes=[("SRT files", "*.srt")])
    ),
).pack(side="left")

tk.Label(srt_frame, textvariable=srt_path_var, fg="gray", anchor="w").pack(
    side="left", padx=10, fill="x", expand=True
)

# Video File Selection Frame
video_frame = tk.LabelFrame(root, text=" 2. Select Video (Optional for Video Burn-in) ", padx=10, pady=5)
video_frame.pack(fill="x", padx=15, pady=8)

tk.Button(
    video_frame,
    text="Browse Video...",
    command=lambda: video_path_var.set(
        filedialog.askopenfilename(filetypes=[("Video files", "*.mp4 *.mkv *.avi")])
    ),
).pack(side="left")

tk.Label(video_frame, textvariable=video_path_var, fg="gray", anchor="w").pack(
    side="left", padx=10, fill="x", expand=True
)

# Actions Frame
actions_frame = tk.LabelFrame(root, text=" Actions ", padx=10, pady=10)
actions_frame.pack(fill="x", padx=15, pady=8)

tk.Button(
    actions_frame,
    text="Fix SRT",
    width=14,
    font=("Tahoma", 9, "bold"),
    command=process_fix_srt_only,
).pack(side="left", padx=5, expand=True)

tk.Button(
    actions_frame,
    text="Export ASS",
    width=14,
    font=("Tahoma", 9, "bold"),
    command=process_export_ass_only,
).pack(side="left", padx=5, expand=True)

tk.Button(
    actions_frame,
    text="Burn-in Video",
    width=14,
    bg="#4CAF50",
    fg="white",
    font=("Tahoma", 9, "bold"),
    command=process_video_burnin,
).pack(side="left", padx=5, expand=True)

# Status Label
status_label = tk.Label(root, text="", font=("Tahoma", 9))
status_label.pack(pady=5)

if __name__ == "__main__":
    root.mainloop()

