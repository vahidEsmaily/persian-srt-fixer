import argparse

from cli import run_cli
from core import (
    ENGLISH_PATTERN,
    LRI,
    PDI,
    RLI,
    convert_srt_to_ass,
    ensure_single_extension,
    fix_srt_bidi,
    format_path_display,
    get_default_style_config,
    hex_to_ass_color,
    reshape_bidi,
)
from gui import HAS_TKINTER, run_gui

# Re-exporting core functions for backwards compatibility
__all__ = [
    "fix_srt_bidi",
    "convert_srt_to_ass",
    "reshape_bidi",
    "hex_to_ass_color",
    "get_default_style_config",
    "ensure_single_extension",
    "format_path_display",
    "RLI",
    "LRI",
    "PDI",
    "ENGLISH_PATTERN",
    "run_cli",
    "run_gui",
]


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
