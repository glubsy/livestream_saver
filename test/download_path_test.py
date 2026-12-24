from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

from livestream_saver.download import YoutubeLiveStream
from livestream_saver.util import create_output_dir


class TestNativeDownloadPath(TestCase):
    def test_ytdlp_home_does_not_override_capture_directory(self):
        with TemporaryDirectory() as tmp:
            output_dir = Path(tmp)
            capture_dir = create_output_dir(output_dir, "test_video")
            with patch.object(YoutubeLiveStream, "setup_logger", return_value=Mock()):
                stream = YoutubeLiveStream(
                    video_id="test_video",
                    session=Mock(),
                    notifier=Mock(),
                    output_dir=capture_dir,
                    use_ytdl=False,
                    ytdl_opts={"paths": {"home": str(output_dir)}},
                )
            self.assertEqual(stream.output_dir, output_dir / "stream_capture_test_video")
            self.assertEqual(stream.video_outpath, capture_dir / "vid")
            self.assertEqual(stream.audio_outpath, capture_dir / "aud")
