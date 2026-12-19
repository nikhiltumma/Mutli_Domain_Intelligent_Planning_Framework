
import unittest
import urllib.error

from unittest.mock import patch

from app.core.exceptions import (
    AIServiceError,
    AIServiceUnavailableError,
    AIServiceTimeoutError,
    AIResponseError,
)

from app.core.error_handlers import translate_ai_error
from app.extraction import extract_journal


class TestErrors(unittest.TestCase):

    def test_exception_inheritance(self):

        for error_type in [
            AIServiceUnavailableError,
            AIServiceTimeoutError,
            AIResponseError,
        ]:
            self.assertTrue(
                issubclass(error_type, AIServiceError)
            )

            self.assertTrue(
                issubclass(error_type, RuntimeError)
            )

    def test_unavailable_status(self):

        error = AIServiceUnavailableError(
            "Service unavailable"
        )

        response = translate_ai_error(error)

        self.assertEqual(response.status_code, 503)

    def test_timeout_status(self):

        error = AIServiceTimeoutError("Timed out")

        response = translate_ai_error(error)

        self.assertEqual(response.status_code, 504)

    def test_invalid_response_status(self):

        error = AIResponseError("Invalid response")

        response = translate_ai_error(error)

        self.assertEqual(response.status_code, 502)

    @patch("app.extraction.urllib.request.urlopen")
    def test_direct_timeout(self, mock_urlopen):

        mock_urlopen.side_effect = TimeoutError()

        with self.assertRaises(AIServiceTimeoutError):
            extract_journal("Study Python")

    @patch("app.extraction.urllib.request.urlopen")
    def test_wrapped_timeout(self, mock_urlopen):

        mock_urlopen.side_effect = urllib.error.URLError(
            TimeoutError()
        )

        with self.assertRaises(AIServiceTimeoutError):
            extract_journal("Study Python")

    @patch("app.extraction.urllib.request.urlopen")
    def test_connection_failure(self, mock_urlopen):

        mock_urlopen.side_effect = urllib.error.URLError(
            "Connection refused"
        )

        with self.assertRaises(
            AIServiceUnavailableError
        ):
            extract_journal("Study Python")


if __name__ == "__main__":
    unittest.main()
