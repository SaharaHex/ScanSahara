import unittest
from unittest.mock import patch, MagicMock
from metadata_extractor import extract_metadata

class TestExtractMetadata(unittest.TestCase):
    @patch("metadata_extractor.Path")
    @patch("metadata_extractor.magic.from_file")
    @patch("metadata_extractor.compute_all_hashes")
    @patch("metadata_extractor.decode_permissions")
    @patch("metadata_extractor.icon_for")
    @patch("metadata_extractor.Image.open")
    @patch("metadata_extractor.os.name", "posix")
    @patch("metadata_extractor.get_file_owner")
    def test_extract_metadata_success(
        self, mock_get_file_owner, mock_image_open, mock_icon_for,
        mock_decode_permissions, mock_compute_hashes,
        mock_magic_from_file, mock_path
    ):
        # Setup mock Path object
        mock_path_obj = MagicMock()
        mock_path_obj.name = "test.jpg"
        mock_path_obj.resolve.return_value = "/mock/path/test.jpg"
        mock_path_obj.stat.return_value = MagicMock(
            st_size=1024,
            st_ctime=1609459200,  # Jan 1, 2021
            st_mtime=1609545600,  # Jan 2, 2021
            st_mode=0o100755,
            st_uid=1000
        )
        mock_path.return_value = mock_path_obj

        # Setup mock magic
        mock_magic_from_file.side_effect = ["image/jpeg", "JPEG image"]

        # Setup mock hashes
        mock_compute_hashes.return_value = {"MD5": "abc123", "SHA256": "def456"}

        # Setup mock permissions
        mock_decode_permissions.return_value = ["rwxr-xr-x"]

        # Setup mock icons
        mock_icon_for.side_effect = lambda key, show: f"[{key}]"

        # Setup mock owner
        #mock_get_owner.return_value = 'testuser'
        mock_get_file_owner.return_value = "mockuser"

        # Setup mock image metadata
        mock_image = MagicMock()
        mock_image.info = {"Author": "Test", "Camera": "MockCam"}
        mock_image_open.return_value = mock_image

        # Run test
        metadata = extract_metadata("test.jpg")

        # Assertions
        self.assertIn("[file]File: test.jpg", metadata)
        self.assertIn("[mime]MIME Type: image/jpeg", metadata)
        self.assertIn("  MD5: abc123", metadata)
        self.assertIn("  SHA256: def456", metadata)
        self.assertIn("[owner]Owner: mockuser", metadata)
        self.assertIn("  Author: Test", metadata)
        self.assertIn("  Camera: MockCam", metadata)

    @patch("metadata_extractor.Path")
    @patch("metadata_extractor.magic.from_file", side_effect=Exception("Magic error"))
    @patch("metadata_extractor.compute_all_hashes", return_value={})
    @patch("metadata_extractor.decode_permissions", return_value=[])
    @patch("metadata_extractor.icon_for", return_value="[icon]")
    @patch("metadata_extractor.Image.open", side_effect=Exception("Not an image"))
    def test_extract_metadata_fallbacks(
        self, *_mocks
    ):
        mock_path_obj = MagicMock()
        mock_path_obj.name = "test.txt"
        mock_path_obj.resolve.return_value = "/mock/path/test.txt"
        mock_path_obj.stat.return_value = MagicMock(
            st_size=512,
            st_ctime=1609459200,
            st_mtime=1609545600,
            st_mode=0o100644,
            st_uid=1000
        )
        with patch("metadata_extractor.Path", return_value=mock_path_obj):
            metadata = extract_metadata("test.txt")

        self.assertIn("Error detecting type", "\n".join(metadata))
        self.assertIn("No image metadata found.", "\n".join(metadata))

if __name__ == "__main__":
    unittest.main()
