import json
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from pydantic import ValidationError

from app.core.exceptions import (
    AIResponseError,
    AIServiceTimeoutError,
)

from app.document_storage import DOCUMENT_STORAGE_DIR

from app.healthcare.document_reader import (
    DocumentPage,
    DocumentReadError,
    read_document,
)

from app.healthcare.document_schemas import (
    HealthcareDocumentExtraction,
)

from app.healthcare.document_extraction import (
    apply_semantic_validation,
    build_extraction_prompt,
    extract_healthcare_document,
    normalize_text,
    verify_source_evidence,
)


class TestDocumentReader(unittest.TestCase):

    def setUp(self):

        self.folder = TemporaryDirectory(
            dir=DOCUMENT_STORAGE_DIR
        )

        self.addCleanup(self.folder.cleanup)

        self.root = Path(self.folder.name)

    def test_valid_txt(self):

        path = self.root / "report.txt"

        path.write_text(
            "Two nurses are available.",
            encoding="utf-8",
        )

        pages = read_document(str(path))

        self.assertEqual(len(pages), 1)

        self.assertEqual(pages[0].page_number, 1)

        self.assertEqual(
            pages[0].text,
            "Two nurses are available.",
        )

    def test_empty_document(self):

        path = self.root / "empty.txt"

        path.write_bytes(b"")

        with self.assertRaises(DocumentReadError):
            read_document(str(path))

    def test_blank_document(self):

        path = self.root / "blank.txt"

        path.write_text("    ", encoding="utf-8")

        with self.assertRaises(DocumentReadError):
            read_document(str(path))

    def test_missing_document(self):

        with self.assertRaises(DocumentReadError):
            read_document(str(self.root / "missing.txt"))

    def test_unsupported_extension(self):

        path = self.root / "invalid.exe"

        path.write_bytes(b"invalid")

        with self.assertRaises(DocumentReadError):
            read_document(str(path))

    def test_invalid_encoding(self):

        path = self.root / "invalid.txt"

        path.write_bytes(b"\xff\xfe\xfa")

        with self.assertRaises(DocumentReadError):
            read_document(str(path))

    def test_character_limit(self):

        path = self.root / "large.txt"

        path.write_text(
            "A" * 20001,
            encoding="utf-8",
        )

        with self.assertRaises(DocumentReadError):
            read_document(str(path))

    def test_outside_storage(self):

        path = DOCUMENT_STORAGE_DIR.parent / "outside.txt"

        with self.assertRaisesRegex(
            DocumentReadError,
            "outside",
        ):
            read_document(str(path))


class TestDocumentIntelligence(unittest.TestCase):

    def setUp(self):

        self.pages = [
            DocumentPage(
                page_number=1,
                text="MRI preparation requires 60 minutes.",
            )
        ]

    def create_extraction(
        self,
        quotation="MRI preparation requires 60 minutes.",
        role=None,
        equipment=None,
        page=1,
        duration=60,
    ):

        return HealthcareDocumentExtraction.model_validate({
            "staff": [],
            "equipment": [],
            "activities": [
                {
                    "title": "MRI preparation",
                    "duration_minutes": duration,
                    "required_role": role,
                    "required_equipment_type": equipment,
                    "evidence": {
                        "page_number": page,
                        "quotation": quotation,
                    },
                }
            ],
        })

    def test_valid_evidence(self):

        result = self.create_extraction()

        verify_source_evidence(result, self.pages)

    def test_invented_quotation(self):

        result = self.create_extraction(
            quotation="MRI preparation requires 90 minutes."
        )

        with self.assertRaises(AIResponseError):
            verify_source_evidence(result, self.pages)

    def test_invalid_page(self):

        result = self.create_extraction(page=2)

        with self.assertRaises(AIResponseError):
            verify_source_evidence(result, self.pages)

    def test_whitespace_normalization(self):

        self.assertEqual(
            normalize_text("MRI   preparation\nrequires"),
            "MRI preparation requires",
        )

    def test_invalid_duration(self):

        with self.assertRaises(ValidationError):
            self.create_extraction(duration=-10)

    def test_unsupported_role(self):

        result = self.create_extraction(
            role="radiologist"
        )

        validated = apply_semantic_validation(result)

        self.assertIsNone(
            validated.activities[0].required_role
        )

    def test_unsupported_equipment(self):

        result = self.create_extraction(
            equipment="MRI Machine"
        )

        validated = apply_semantic_validation(result)

        self.assertIsNone(
            validated.activities[0].required_equipment_type
        )

    def test_explicit_role(self):

        result = self.create_extraction(
            quotation=(
                "MRI preparation requires 60 minutes. "
                "Required role: MRI technician."
            ),
            role="MRI technician",
        )

        validated = apply_semantic_validation(result)

        self.assertEqual(
            validated.activities[0].required_role,
            "MRI technician",
        )

    def test_explicit_equipment(self):

        result = self.create_extraction(
            quotation="Required equipment: MRI Machine.",
            equipment="MRI Machine",
        )

        validated = apply_semantic_validation(result)

        self.assertEqual(
            validated.activities[0].required_equipment_type,
            "MRI Machine",
        )

    def test_incorrect_role(self):

        result = self.create_extraction(
            quotation="Required role: nurse.",
            role="radiologist",
        )

        validated = apply_semantic_validation(result)

        self.assertIsNone(
            validated.activities[0].required_role
        )

    def test_original_input_preservation(self):

        result = self.create_extraction(
            role="radiologist",
            equipment="MRI Machine",
        )

        apply_semantic_validation(result)

        self.assertEqual(
            result.activities[0].required_role,
            "radiologist",
        )

        self.assertEqual(
            result.activities[0].required_equipment_type,
            "MRI Machine",
        )

    def test_duration_preservation(self):

        result = self.create_extraction(
            role="radiologist"
        )

        validated = apply_semantic_validation(result)

        self.assertEqual(
            validated.activities[0].duration_minutes,
            60,
        )

    def test_empty_prompt(self):

        with self.assertRaises(ValueError):
            build_extraction_prompt([])

    def test_prompt_generation(self):

        prompt = build_extraction_prompt(self.pages)

        self.assertIn(
            "MRI preparation requires 60 minutes.",
            prompt,
        )

        self.assertIn("page_number", prompt)

    @patch(
        "app.healthcare.document_extraction."
        "urllib.request.urlopen"
    )
    def test_ai_timeout(self, mock_urlopen):

        mock_urlopen.side_effect = TimeoutError()

        with self.assertRaises(AIServiceTimeoutError):
            extract_healthcare_document(self.pages)

    @patch(
        "app.healthcare.document_extraction."
        "urllib.request.urlopen"
    )
    def test_invalid_ai_json(self, mock_urlopen):

        response = (
            mock_urlopen.return_value
            .__enter__.return_value
        )

        response.read.return_value = b"invalid json"

        with self.assertRaises(AIResponseError):
            extract_healthcare_document(self.pages)

    @patch(
        "app.healthcare.document_extraction."
        "urllib.request.urlopen"
    )
    def test_truncated_response(self, mock_urlopen):

        response = (
            mock_urlopen.return_value
            .__enter__.return_value
        )

        response.read.return_value = json.dumps({
            "done": True,
            "done_reason": "length",
            "response": "{}",
        }).encode("utf-8")

        with self.assertRaises(AIResponseError):
            extract_healthcare_document(self.pages)

    @patch(
        "app.healthcare.document_extraction."
        "urllib.request.urlopen"
    )
    def test_complete_extraction_pipeline(
        self,
        mock_urlopen,
    ):

        original = self.create_extraction(
            role="radiologist",
            equipment="MRI Machine",
        )

        response = (
            mock_urlopen.return_value
            .__enter__.return_value
        )

        response.read.return_value = json.dumps({
            "done": True,
            "done_reason": "stop",
            "response": original.model_dump_json(),
        }).encode("utf-8")

        result = extract_healthcare_document(
            self.pages
        )

        activity = result.activities[0]

        self.assertIsNone(activity.required_role)

        self.assertIsNone(
            activity.required_equipment_type
        )

        self.assertEqual(
            activity.duration_minutes,
            60,
        )

        mock_urlopen.assert_called_once()


if __name__ == "__main__":
    unittest.main()