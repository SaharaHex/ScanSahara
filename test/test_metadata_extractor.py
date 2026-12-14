import unittest
from unittest.mock import patch, MagicMock
from pathlib import Path
from metadata_extractor import extract_metadata, format_metadata

class TestMetadataExtractor(unittest.TestCase):

    @patch("metadata_extractor.extract_video_codec_info")
    @patch("metadata_extractor.magic.from_file")
    @patch("metadata_extractor.compute_all_hashes")
    @patch("metadata_extractor.get_file_owner")
    @patch("metadata_extractor.Image.open")
    @patch("metadata_extractor.query_hash")
    def test_extract_metadata_with_virustotal(
        self, mock_query_hash, mock_image_open, mock_get_owner,
        mock_compute_hashes, mock_magic, mock_extract_video
    ):
        # Setup
        test_path = "test_file.txt"
        mock_stat = MagicMock()
        mock_stat.st_size = 1024
        mock_stat.st_ctime = 1600000000
        mock_stat.st_mtime = 1600000500
        mock_stat.st_mode = 0o100755
        mock_stat.st_uid = 1000

        mock_path = MagicMock(spec=Path)
        mock_path.stat.return_value = mock_stat
        mock_path.name = "test_file.txt"
        mock_path.resolve.return_value = Path("/mock/path/test_file.txt")

        # Mocks
        mock_magic.side_effect = ["text/plain", "ASCII text"]
        mock_compute_hashes.return_value = {"MD5": "abc", "SHA256": "def"} # Setup mock hashes
        mock_query_hash.return_value = {
            "malicious": 1,
            "suspicious": 0,
            "harmless": 5,
            "detections": {"EngineX": "malicious"}
        }
        mock_get_owner.return_value = "mockuser" # Setup mock owner
        mock_image_open.return_value.info = {"dpi": (72, 72)}  # Setup mock image metadata
        mock_extract_video.return_value = {
            "Video Codec": "h264",
            "Aspect Ratio": "16:9 Widescreen",
            "Audio Channels": "Stereo",
            "Sample Rate": "48,000 Hz"
        } # Setup mock video metadata

        # Patch Path to return mock
        with patch("metadata_extractor.Path", return_value=mock_path):
            result = extract_metadata(test_path, check_virustotal=True)

        # Assertions
        self.assertEqual(result["mime_type"], "text/plain")
        self.assertEqual(result["file_type"], "ASCII text")
        self.assertEqual(result["perm_code"], "755")
        self.assertEqual(result["hashes"]["SHA256"], "def")
        self.assertEqual(result["vt_result"]["malicious"], 1)
        self.assertEqual(result["owner"], "mockuser")
        self.assertIn("dpi", result["image_info"])
        self.assertEqual(result["video_info"]["Video Codec"], "h264")
        self.assertEqual(result["video_info"]["Aspect Ratio"],"16:9 Widescreen")
        self.assertEqual(result["video_info"]["Audio Channels"],"Stereo")
        self.assertEqual(result["video_info"]["Sample Rate"],"48,000 Hz")

    def test_format_metadata_basic(self):
        mock_data = {
            "path": Path("sample.txt"),
            "stats": MagicMock(st_size=2048, st_ctime=1600000000, st_mtime=1600000500),
            "mime_type": "text/plain",
            "file_type": "ASCII text",
            "perm_code": "644",
            "hashes": {"MD5": "abc", "SHA256": "def"},
            "sha256": "def",
            "vt_result": None,
            "owner": "[Unavailable]",
            "image_info": None,
            "video_info": None
        }

        with patch("metadata_extractor.icon_for", return_value="🔹"), \
             patch("metadata_extractor.decode_permissions", return_value=["r--", "rw-"]): # Setup mock permissions
            output = format_metadata(mock_data, show_icon=True)

        self.assertTrue(any("File: sample.txt" in line for line in output))
        self.assertIn("MIME Type: text/plain", "\n".join(output))
        self.assertIn("No image metadata found.", "\n".join(output))

    def test_format_metadata_video_info(self):
        mock_data = {
            "path": Path("sample.mp4"),
            "stats": MagicMock(st_size=2048, st_ctime=1600000000, st_mtime=1600000500),
            "mime_type": "video/mp4",
            "file_type": "ISO Media",
            "perm_code": "644",
            "hashes": {"MD5": "abc", "SHA256": "def"},
            "sha256": "def",
            "vt_result": None,
            "owner": "[Unavailable]",
            "image_info": None,
            "video_info": {"Video Codec": "h264", "Audio Codec": "AAC"}
        }

        with patch("metadata_extractor.icon_for", return_value="🔹"), \
             patch("metadata_extractor.decode_permissions", return_value=[]):
            output = format_metadata(mock_data, show_icon=True)

        joined = "\n".join(output)
        self.assertIn("Video Codec Information:", joined)
        self.assertIn("Video Codec: h264", joined)
        self.assertIn("Audio Codec: AAC", joined)

    def test_format_metadata_video_without_audio(self):
        mock_data = {
            "path": Path("sample.mp4"),
            "stats": MagicMock(st_size=2048, st_ctime=1600000000, st_mtime=1600000500),
            "mime_type": "video/mp4",
            "file_type": "ISO Media",
            "perm_code": "644",
            "hashes": {"MD5": "abc", "SHA256": "def"},
            "sha256": "def",
            "vt_result": None,
            "owner": "[Unavailable]",
            "image_info": None,
            "video_info": {"Video Codec": "h264","Resolution": "1920x1080"}
        }

        with patch("metadata_extractor.icon_for", return_value="🔹"), \
             patch("metadata_extractor.decode_permissions", return_value=[]):
            output = format_metadata(mock_data, show_icon=True)

        joined = "\n".join(output)

        self.assertIn("Video Codec: h264", joined)
        self.assertNotIn("Audio Codec:", joined)

if __name__ == "__main__":
    unittest.main()