from livestream_saver.merge import collect, sanitize_filename, get_filetype
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase


class TestCollectSegments(TestCase):
    def test_ignores_finder_metadata_and_other_non_segment_files(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            names = ["0000000001_video.ts", "0000000000_video.ts",
                     "._0000000000_video.ts", "notes.ts", "abc_video.ts"]
            for name in names:
                (path / name).touch()
            (path / "0000000002_video.ts").mkdir()
            self.assertEqual(
                [p.name for p in collect(path)],
                ["0000000000_video.ts", "0000000001_video.ts"],
            )


class TestSanitizeFilename(TestCase):
    def test_sanitize_filename(self):
        illegal_windows_chars = r'<>:"/\|?*'
        # input, expected
        tests = (
            ("a" * 300, "a" * 255),
            ("a" * 300 + ".mp4", "a" * (255 - len(".mp4")) + ".mp4"),
            ("きょうもapexの練習だー.mkv", "きょうもapexの練習だー.mkv"),
            ("き?ょ*<う?も>a?p?e/x?|の?\\練?習::?だ?ー??.mkv", "きょうもapexの練習だー.mkv"),
            ("きょうもapexの練習だー" * 100 + ".mkv", "きょうもapexの練習だーきょうもapexの練習だーきょうもapexの練習だーきょうもapexの練習だーきょうもapexの練習だーきょうもapexの練習だーきょうもapexの練習だーきょうもapexの練習だーき.mkv"),
        )
        for test in tests:
            res = sanitize_filename(test[0])
            assert test[1] == res
            assert len(res) <= 255
            for char in illegal_windows_chars:
                assert char not in res


class TestGetFiletype(TestCase):
    def test_get_filetype(self):
        assert get_filetype(
            Path(__file__).parent / "samples" / "img.png") == "png"
        assert get_filetype(
            Path(__file__).parent / "samples" / "img.jpg") == "jpg"
        assert get_filetype(
            Path(__file__).parent / "samples" / "img.webp") == "webp"
