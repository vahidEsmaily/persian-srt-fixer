import os
import re
import sys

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
