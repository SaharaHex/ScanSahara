import unittest
from unittest.mock import patch, MagicMock
from api.virustotal_api import query_hash, parse_results

class TestVirusTotalAPI(unittest.TestCase):

    @patch("api.virustotal_api.requests.get")
    def test_query_hash_success(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "data": {
                "attributes": {
                    "last_analysis_date": 1600000000,
                    "last_analysis_stats": {
                        "malicious": 2,
                        "suspicious": 1,
                        "harmless": 5
                    },
                    "last_analysis_results": {
                        "EngineA": {"category": "malicious"},
                        "EngineB": {"category": "undetected"},
                        "EngineC": {"category": "suspicious"}
                    }
                }
            }
        }
        mock_get.return_value = mock_response

        result = query_hash("dummyhash")
        self.assertEqual(result["malicious"], 2)
        self.assertEqual(result["suspicious"], 1)
        self.assertEqual(result["harmless"], 5)
        self.assertIn("EngineA", result["detections"])
        self.assertIn("EngineC", result["detections"])
        self.assertNotIn("EngineB", result["detections"])

    @patch("api.virustotal_api.requests.get")
    def test_query_hash_not_found(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response

        result = query_hash("nonexistenthash")
        self.assertEqual(result["error"], "Hash not found in VirusTotal database.")

    @patch("api.virustotal_api.requests.get")
    def test_query_hash_unexpected_status(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_get.return_value = mock_response

        result = query_hash("errorhash")
        self.assertIn("Unexpected response", result["error"])

    @patch("api.virustotal_api.requests.get", side_effect=Exception("Connection failed"))
    def test_query_hash_exception(self, mock_get):
        result = query_hash("exceptionhash")
        self.assertIn("Request failed", result["error"])

    def test_parse_results_invalid_structure(self):
        malformed_data = {"unexpected": "structure"}
        result = parse_results(malformed_data)
        self.assertIn("Failed to parse results", result["error"])

if __name__ == "__main__":
    unittest.main()