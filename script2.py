import re

def convert_srt_to_ass_for_vlc(input_srt, output_ass):
    # هدر استاندارد ASS با تنظیم فونت فارسی و راست‌چین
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
        # تبدیل زمان بندی SRT به ASS
        srt_time = srt_time.replace(",", ".")
        h, m, s = srt_time.split(":")
        return f"{int(h)}:{m}:{s[:5]}"

    with open(input_srt, "r", encoding="utf-8") as f:
        content = f.read()

    blocks = content.strip().split("\n\n")
    ass_lines = [ass_header]

    RLI, LRI, PDI = "\u2067", "\u2066", "\u2069"
    english_pattern = re.compile(r"([a-zA-Z0-9\s\-_:\.]+[a-zA-Z0-9])")

    for block in blocks:
        lines = block.split("\n")
        if len(lines) >= 3:
            times = lines[1].split(" --> ")
            start = srt_time_to_ass(times[0].strip())
            end = srt_time_to_ass(times[1].strip())

            text_lines = lines[2:]
            processed_text = []
            for t in text_lines:
                # اصلاح چیدمان انگلیسی و کل خط
                t_fixed = english_pattern.sub(rf"{LRI}\1{PDI}", t.strip())
                t_fixed = f"{RLI}{t_fixed}{PDI}"
                processed_text.append(t_fixed)

            dialogue_text = r"\N".join(processed_text)
            ass_lines.append(
                f"Dialogue: 0,{start},{end},Default,,0,0,0,,{dialogue_text}\n"
            )

    with open(output_ass, "w", encoding="utf-8-sig") as f:
        f.writelines(ass_lines)
