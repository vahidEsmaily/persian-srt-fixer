import os
import subprocess
import sys

from core import (
    convert_srt_to_ass,
    ensure_single_extension,
    fix_srt_bidi,
    format_path_display,
    hex_to_ass_color,
    reshape_bidi,
)
from help_dialog import open_help_window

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


class DashedDropBox:
    """Custom Drag & Drop Upload Zone widget with dashed borders, hover effects, and file controls."""

    def __init__(
        self,
        parent,
        title,
        file_var,
        browse_filetypes,
        on_drop_callback=None,
        has_dnd=False,
        icon_text="📄",
        hint_text="Drag & drop file here",
    ):
        self.parent = parent
        self.title = title
        self.file_var = file_var
        self.browse_filetypes = browse_filetypes
        self.on_drop_callback = on_drop_callback
        self.has_dnd = has_dnd
        self.icon_text = icon_text
        self.hint_text = hint_text
        self.is_hovered = False

        self.frame = tk.Frame(parent)
        self.canvas = tk.Canvas(self.frame, highlightthickness=0, height=115)
        self.canvas.pack(fill="both", expand=True)

        self.content_frame = tk.Frame(self.canvas)
        self.canvas_window = self.canvas.create_window((0, 0), window=self.content_frame, anchor="center")

        # Header Row: Icon + Title
        header_frame = tk.Frame(self.content_frame)
        header_frame.pack(anchor="center", pady=(4, 2))

        self.lbl_icon = tk.Label(header_frame, text=icon_text, font=("Tahoma", 11))
        self.lbl_icon.pack(side="left", padx=2)

        self.lbl_title = tk.Label(header_frame, text=title, font=("Tahoma", 9, "bold"))
        self.lbl_title.pack(side="left", padx=2)

        # 1. Empty State Frame (Hint + Browse Button)
        self.empty_frame = tk.Frame(self.content_frame)
        self.lbl_hint = tk.Label(self.empty_frame, text=hint_text, font=("Tahoma", 8), fg="gray")
        self.lbl_hint.pack(anchor="center", pady=(0, 4))

        self.btn_browse = tk.Button(
            self.empty_frame,
            text="Browse...",
            font=("Tahoma", 8),
            cursor="hand2",
            command=self.browse_file,
            padx=8,
            pady=1,
        )
        self.btn_browse.pack(anchor="center")

        # 2. Selected State Frame (Checkmark + Filename + Change/Clear Buttons)
        self.selected_frame = tk.Frame(self.content_frame)

        self.status_subframe = tk.Frame(self.selected_frame)
        self.status_subframe.pack(anchor="center", pady=(0, 4))

        self.lbl_check = tk.Label(
            self.status_subframe, text="✔", font=("Tahoma", 9, "bold"), fg="#4CAF50"
        )
        self.lbl_check.pack(side="left", padx=(0, 4))

        self.lbl_filename = tk.Label(
            self.status_subframe,
            text="",
            font=("Tahoma", 8, "bold"),
            fg="#4CAF50",
            wraplength=180,
            justify="center",
        )
        self.lbl_filename.pack(side="left")

        actions_subframe = tk.Frame(self.selected_frame)
        actions_subframe.pack(anchor="center")

        self.btn_change = tk.Button(
            actions_subframe,
            text="Change",
            font=("Tahoma", 8),
            cursor="hand2",
            command=self.browse_file,
            padx=6,
            pady=1,
        )
        self.btn_change.pack(side="left", padx=2)

        self.btn_clear = tk.Button(
            actions_subframe,
            text="✕ Clear",
            font=("Tahoma", 8, "bold"),
            cursor="hand2",
            command=self.clear_file,
            fg="#E53935",
            padx=6,
            pady=1,
        )
        self.btn_clear.pack(side="left", padx=2)

        # Bindings & State Tracking
        self.canvas.bind("<Configure>", self.on_configure)
        self.file_var.trace_add("write", lambda *args: self.update_state())

        if self.has_dnd:
            self.register_dnd(self.canvas)
            self.register_dnd(self.frame)
            self.register_dnd(self.content_frame)
            self.register_dnd(self.lbl_icon)
            self.register_dnd(self.lbl_title)
            self.register_dnd(self.lbl_hint)
            self.register_dnd(self.empty_frame)

        self.update_state()

    def register_dnd(self, widget):
        try:
            widget.drop_target_register(DND_FILES)
            widget.dnd_bind("<<Drop>>", self.handle_drop)
            widget.dnd_bind("<<DropEnter>>", self.handle_drag_enter)
            widget.dnd_bind("<<DropLeave>>", self.handle_drag_leave)
        except Exception:
            pass

    def handle_drag_enter(self, event):
        self.is_hovered = True
        self.draw_border()

    def handle_drag_leave(self, event):
        self.is_hovered = False
        self.draw_border()

    def handle_drop(self, event):
        self.is_hovered = False
        if self.on_drop_callback:
            self.on_drop_callback(event)
        self.draw_border()

    def browse_file(self):
        filename = filedialog.askopenfilename(filetypes=self.browse_filetypes)
        if filename:
            self.file_var.set(filename)

    def clear_file(self):
        self.file_var.set("")

    def on_configure(self, event):
        w, h = event.width, event.height
        self.canvas.coords(self.canvas_window, w / 2, h / 2)
        self.draw_border()

    def update_state(self):
        val = self.file_var.get()
        if val:
            self.empty_frame.pack_forget()
            self.selected_frame.pack(anchor="center")
            filename = os.path.basename(val)
            if len(filename) > 24:
                display_name = filename[:11] + "..." + filename[-10:]
            else:
                display_name = filename
            self.lbl_filename.config(text=display_name)
        else:
            self.selected_frame.pack_forget()
            self.empty_frame.pack(anchor="center")

        self.draw_border()

    def draw_border(self):
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 10 or h < 10:
            return

        has_file = bool(self.file_var.get())

        if self.is_hovered:
            border_color = "#29B6F6"  # Blue hover border
            dash_pattern = (6, 3)
            border_width = 2
        elif has_file:
            border_color = "#4CAF50"  # Green border for loaded file
            dash_pattern = (4, 4)
            border_width = 2
        else:
            border_color = "#78909C"  # Soft neutral border
            dash_pattern = (6, 4)
            border_width = 2

        self.canvas.delete("border_rect")
        self.canvas.create_rectangle(
            4,
            4,
            w - 4,
            h - 4,
            outline=border_color,
            width=border_width,
            dash=dash_pattern,
            tags="border_rect",
        )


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
            ext = os.path.splitext(raw_path)[1].lower()
            if ext == ".srt":
                srt_path_var.set(raw_path)
                status_label.config(text="Loaded SRT file via Drag & Drop", fg="green")
            elif ext in [".mp4", ".mkv", ".avi", ".mov", ".flv", ".webm", ".m4v"]:
                video_path_var.set(raw_path)
                status_label.config(text="Loaded Video file via Drag & Drop", fg="green")
            else:
                messagebox.showwarning("Invalid File", "Please drop a valid .srt or video file.")

    def handle_video_drop(event):
        raw_path = parse_dropped_file(event.data)
        if raw_path:
            ext = os.path.splitext(raw_path)[1].lower()
            if ext in [".mp4", ".mkv", ".avi", ".mov", ".flv", ".webm", ".m4v"]:
                video_path_var.set(raw_path)
                status_label.config(text="Loaded Video file via Drag & Drop", fg="green")
            elif ext == ".srt":
                srt_path_var.set(raw_path)
                status_label.config(text="Loaded SRT file via Drag & Drop", fg="green")
            else:
                messagebox.showwarning("Invalid File", "Please drop a valid video or .srt file.")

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
    root.geometry("600x690")
    root.minsize(580, 670)
    root.resizable(True, True)

    # --- Setup Window Icon ---
    for icon_file in ["assets/icon.png", "assets/icon.svg"]:
        icon_path = os.path.join(os.path.dirname(__file__), icon_file)
        if os.path.exists(icon_path):
            try:
                app_icon = tk.PhotoImage(file=icon_path)
                root.iconphoto(True, app_icon)
                break
            except Exception:
                pass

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
    file_frame = tk.LabelFrame(root, text=" 1. Select Files (Drag & Drop Supported) ", padx=10, pady=8)
    file_frame.pack(fill="x", padx=15, pady=6)
    file_frame.grid_columnconfigure(0, weight=1)
    file_frame.grid_columnconfigure(1, weight=1)

    srt_drop_box = DashedDropBox(
        file_frame,
        title="SRT Subtitle",
        file_var=srt_path_var,
        browse_filetypes=[("SRT Subtitle files", "*.srt")],
        on_drop_callback=handle_srt_drop,
        has_dnd=HAS_DND,
        icon_text="📄",
        hint_text="Drag & drop .srt file here",
    )
    srt_drop_box.frame.grid(row=0, column=0, sticky="nsew", padx=6, pady=4)

    video_drop_box = DashedDropBox(
        file_frame,
        title="Video File",
        file_var=video_path_var,
        browse_filetypes=[("Video files", "*.mp4 *.mkv *.avi *.mov *.flv *.webm *.m4v")],
        on_drop_callback=handle_video_drop,
        has_dnd=HAS_DND,
        icon_text="🎬",
        hint_text="Drag & drop video file here",
    )
    video_drop_box.frame.grid(row=0, column=1, sticky="nsew", padx=6, pady=4)

    if HAS_DND:
        root.drop_target_register(DND_FILES)
        root.dnd_bind("<<Drop>>", handle_file_drop)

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
