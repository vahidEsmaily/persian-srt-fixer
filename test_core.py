import argparse
import os
import tempfile
import unittest
from unittest.mock import patch

from cli import run_cli
from core import (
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


class TestCoreSubtitleFixer(unittest.TestCase):

    def test_hex_to_ass_color(self):
        self.assertEqual(hex_to_ass_color("#FFFF00"), "&H0000FFFF")
        self.assertEqual(hex_to_ass_color("#000000", alpha="80"), "&H80000000")
        self.assertEqual(hex_to_ass_color("invalid"), "&H00FFFFFF")

    def test_ensure_single_extension(self):
        self.assertEqual(ensure_single_extension("test", ".srt"), "test.srt")
        self.assertEqual(ensure_single_extension("test.srt", ".srt"), "test.srt")
        self.assertEqual(ensure_single_extension("test.srt.srt", ".srt"), "test.srt")
        self.assertEqual(ensure_single_extension("file.ass.ass", "ass"), "file.ass")

    def test_format_path_display(self):
        self.assertEqual(format_path_display("/short/path.srt", max_len=30), "/short/path.srt")
        long_path = "/very/long/nested/directory/path/structure/to/subtitle_filename.srt"
        formatted = format_path_display(long_path, max_len=30)
        self.assertTrue(len(formatted) <= 30)
        self.assertTrue("subtitle_filename.srt" in formatted)

    def test_fix_srt_bidi(self):
        sample_srt = "1\n00:00:01,000 --> 00:00:04,000\nتست زیرنویس فارسی با English 123\n\n"
        with tempfile.NamedTemporaryFile("w+", delete=False, encoding="utf-8") as in_f:
            in_f.write(sample_srt)
            in_path = in_f.name

        out_path = in_path + "_fixed.srt"
        try:
            fix_srt_bidi(in_path, out_path)
            with open(out_path, "r", encoding="utf-8-sig") as out_f:
                content = out_f.read()
            self.assertIn(RLI, content)
            self.assertIn(LRI, content)
            self.assertIn(PDI, content)
        finally:
            if os.path.exists(in_path):
                os.remove(in_path)
            if os.path.exists(out_path):
                os.remove(out_path)

    def test_convert_srt_to_ass(self):
        sample_srt = "1\n00:00:01,000 --> 00:00:04,000\nسلام دنیا\n\n"
        with tempfile.NamedTemporaryFile("w+", delete=False, encoding="utf-8") as in_f:
            in_f.write(sample_srt)
            in_path = in_f.name

        out_ass_path = in_path + ".ass"
        try:
            convert_srt_to_ass(in_path, out_ass_path, style_config=get_default_style_config())
            with open(out_ass_path, "r", encoding="utf-8-sig") as out_f:
                content = out_f.read()
            self.assertIn("[Script Info]", content)
            self.assertIn("[V4+ Styles]", content)
            self.assertIn("Dialogue: 0,0:00:01.00,0:00:04.00,Default", content)
        finally:
            if os.path.exists(in_path):
                os.remove(in_path)
            if os.path.exists(out_ass_path):
                os.remove(out_ass_path)

    @patch("cli.subprocess.run")
    def test_cli_burn_uses_ass(self, mock_subproc):
        with tempfile.NamedTemporaryFile("w+", suffix=".srt", delete=False, encoding="utf-8") as srt_f:
            srt_f.write("1\n00:00:01,000 --> 00:00:04,000\nسلام تست\n\n")
            srt_path = srt_f.name
        with tempfile.NamedTemporaryFile("w+", suffix=".mp4", delete=False) as vid_f:
            vid_path = vid_f.name

        ass_path = os.path.join(os.path.dirname(srt_path), "fixed_bidi.ass")

        args = argparse.Namespace(
            srt=srt_path,
            video=vid_path,
            burn=True,
            ass=False,
            fix_srt=False,
            output=None,
            font="Vazirmatn",
            size=24,
            text_color="#FFFF00",
            outline_color="#000000",
            box_color="#000000",
            style_type="outline",
            outline_width=2,
            shadow=1,
            align="bottom-center",
            margin_v=30,
            margin_lr=50,
        )

        try:
            run_cli(args)
            self.assertTrue(os.path.exists(ass_path))
            with open(ass_path, "r", encoding="utf-8-sig") as f:
                content = f.read()
            self.assertIn("[Script Info]", content)
            self.assertIn("[V4+ Styles]", content)
            self.assertIn("Dialogue:", content)

            self.assertTrue(mock_subproc.called)
            cmd = mock_subproc.call_args[0][0]
            self.assertEqual(cmd[0], "ffmpeg")
            self.assertIn("-vf", cmd)
            vf_index = cmd.index("-vf") + 1
            self.assertTrue(cmd[vf_index].startswith("ass='"))
            self.assertTrue(cmd[vf_index].endswith(".ass'"))
        finally:
            if os.path.exists(srt_path):
                os.remove(srt_path)
            if os.path.exists(vid_path):
                os.remove(vid_path)
            if os.path.exists(ass_path):
                os.remove(ass_path)


if __name__ == "__main__":
    unittest.main()
