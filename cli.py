import os
import subprocess
import sys

from core import (
    convert_srt_to_ass,
    ensure_single_extension,
    fix_srt_bidi,
    hex_to_ass_color,
)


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
