
import json
import unittest
import urllib.error

from unittest.mock import patch

from app.extraction import extract_journal
from app.schemas import JournalExtraction

from app.core.exceptions import AIResponseError


class TestExtraction(unittest.TestCase):

    def setUp(self):

        self.content = (
            "I want to learn Python. "
            "I will practice daily. "
            "Recursion is difficult for me."
        )

        self.valid_data = {
            "purpose": "Learn Python",
            "actions": ["Practice daily"],
            "deadline": None,
            "blockers": ["Recursion is difficult"],
        }

    def mock_response(self, mock_urlopen, payload):

        response = (
            mock_urlopen.return_value
            .__enter__.return_value
        )

        response.read.return_value = json.dumps(
            payload
        ).encode("utf-8")

    @patch("app.extraction.urllib.request.urlopen")
    def test_valid_extraction(self, mock_urlopen):

        self.mock_response(
            mock_urlopen,
            {
                "response": json.dumps(self.valid_data)
            },
        )

        result = extract_journal(self.content)

        self.assertIsInstance(
            result, JournalExtraction
        )

        self.assertEqual(
            result.purpose, "Learn Python"
        )

        self.assertEqual(
            result.actions, ["Practice daily"]
        )

        self.assertIsNone(result.deadline)

        self.assertEqual(
            result.blockers,
            ["Recursion is difficult"],
        )

    @patch("app.extraction.urllib.request.urlopen")
    def test_invalid_outer_json(self, mock_urlopen):

        response = (
            mock_urlopen.return_value
            .__enter__.return_value
        )

        response.read.return_value = b"Invalid JSON"

        with self.assertRaises(AIResponseError):
            extract_journal(self.content)

    @patch("app.extraction.urllib.request.urlopen")
    def test_invalid_response_structure(self, mock_urlopen):

        self.mock_response(mock_urlopen, [])

        with self.assertRaises(AIResponseError):
            extract_journal(self.content)

    @patch("app.extraction.urllib.request.urlopen")
    def test_invalid_inner_json(self, mock_urlopen):

        self.mock_response(
            mock_urlopen,
            {"response": "Invalid JSON"},
        )

        with self.assertRaises(AIResponseError):
            extract_journal(self.content)

    @patch("app.extraction.urllib.request.urlopen")
    def test_missing_response(self, mock_urlopen):

        self.mock_response(mock_urlopen, {})

        with self.assertRaises(AIResponseError):
            extract_journal(self.content)

    @patch("app.extraction.urllib.request.urlopen")
    def test_invalid_schema(self, mock_urlopen):

        self.valid_data["actions"] = {
            "invalid": "structure"
        }

        self.mock_response(
            mock_urlopen,
            {
                "response": json.dumps(self.valid_data)
            },
        )

        with self.assertRaises(AIResponseError):
            extract_journal(self.content)

    @patch("app.extraction.urllib.request.urlopen")
    def test_null_response(self, mock_urlopen):

        self.mock_response(
            mock_urlopen,
            {"response": None},
        )

        with self.assertRaises(AIResponseError):
            extract_journal(self.content)

    @patch("app.extraction.urllib.request.urlopen")
    def test_http_error(self, mock_urlopen):

        mock_urlopen.side_effect = urllib.error.HTTPError(
            url="http://localhost:11434/api/generate",
            code=500,
            msg="Internal Server Error",
            hdrs=None,
            fp=None,
        )

        with self.assertRaises(AIResponseError):
            extract_journal(self.content)


if __name__ == "__main__":
    unittest.main()
