import unittest
from unittest.mock import MagicMock, patch

from utils import video_utils


def _make_container():
    container = MagicMock()
    container.format.name = "mov,mp4,m4a,3gp,3g2,mj2"
    container.duration = 60_000_000  # microseconds

    video = MagicMock()
    video.codec_context.name = "h264"
    video.codec_context.codec.long_name = "H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10"
    video.width = 1920
    video.height = 1080
    video.average_rate = 30
    video.base_rate = None

    audio = MagicMock()
    audio.codec_context.name = "AAC"
    audio.codec_context.channels = 2
    audio.codec_context.sample_rate = 48000

    container.streams.video = [video]
    container.streams.audio = [audio]
    return container


class TestVideoUtils(unittest.TestCase):

    def setUp(self):
        patcher = patch.object(video_utils, "av")
        self.mock_av = patcher.start()
        self.addCleanup(patcher.stop)

    def test_extract_video_codec_info(self):
        self.mock_av.open.return_value.__enter__.return_value = _make_container()

        info = video_utils.extract_video_codec_info("movie.mp4")

        self.assertEqual(info["Video Codec"], "h264")
        self.assertEqual(info["Audio Codec"], "AAC")
        self.assertEqual(info["Resolution"], "1920x1080")
        self.assertEqual(info["Aspect Ratio"], "16:9 Widescreen")
        self.assertEqual(info["Frame Rate"], "30.00 fps")
        self.assertEqual(info["Duration"], "01:00")
        self.assertIn("Container", info)

    def test_extract_video_codec_info_without_video_stream(self):
        container = _make_container()
        container.streams.video = []
        self.mock_av.open.return_value.__enter__.return_value = container

        self.assertIsNone(video_utils.extract_video_codec_info("audio.mp3"))

    def test_extract_video_codec_info_handles_open_errors(self):
        self.mock_av.open.side_effect = Exception("cannot open")

        self.assertIsNone(video_utils.extract_video_codec_info("broken.mp4"))

    def test_extract_video_codec_info_without_av(self):
        with patch.object(video_utils, "av", None):
            self.assertIsNone(video_utils.extract_video_codec_info("movie.mp4"))

    def test_extract_video_codec_info_includes_aspect_ratio(self):
        self.mock_av.open.return_value.__enter__.return_value = _make_container()

        info = video_utils.extract_video_codec_info("movie.mp4")

        self.assertEqual(info["Aspect Ratio"], "16:9 Widescreen")

if __name__ == "__main__":
    unittest.main()
