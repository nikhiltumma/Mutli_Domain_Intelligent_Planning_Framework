
import os
import unittest

from unittest.mock import patch

from pydantic import ValidationError

from app.core.config import Settings


class TestConfig(unittest.TestCase):

    def create_settings(self, **overrides):

        values = {
            "db_name": "test_database",
            "db_user": "test_user",
            "db_password": "dummy_password",
        }

        values.update(overrides)

        with patch.dict(os.environ, {}, clear=True):
            return Settings(
                _env_file=None,
                **values,
            )

    def test_default_configuration(self):

        config = self.create_settings()

        self.assertEqual(config.db_port, 5432)
        self.assertEqual(config.ollama_model, "llama3.2:3b")
        self.assertEqual(config.planning_timeout, 300)
        self.assertEqual(config.extraction_timeout, 180)
        self.assertEqual(config.readiness_timeout, 3)

    def test_valid_port_boundaries(self):

        for port in [1, 65535]:

            with self.subTest(port=port):

                config = self.create_settings(
                    db_port=port
                )

                self.assertEqual(config.db_port, port)

    def test_invalid_ports(self):

        for port in [-1, 0, 65536, 70000, "hello"]:

            with self.subTest(port=port):

                with self.assertRaises(ValidationError):

                    self.create_settings(db_port=port)

    def test_invalid_timeouts(self):

        scenarios = [
            {"planning_timeout": 0},
            {"extraction_timeout": -10},
            {"readiness_timeout": 0},
        ]

        for scenario in scenarios:

            with self.subTest(scenario=scenario):

                with self.assertRaises(ValidationError):

                    self.create_settings(**scenario)

    def test_secret_masking(self):

        config = self.create_settings()

        self.assertNotIn(
            "dummy_password",
            str(config.db_password),
        )

        self.assertNotIn(
            "dummy_password",
            repr(config),
        )

        self.assertEqual(
            config.db_password.get_secret_value(),
            "dummy_password",
        )

    def test_ollama_url_generation(self):

        config = self.create_settings(
            ollama_base_url="http://localhost:11434/"
        )

        self.assertEqual(
            config.ollama_generate_url,
            "http://localhost:11434/api/generate",
        )

        self.assertEqual(
            config.ollama_tags_url,
            "http://localhost:11434/api/tags",
        )

    def test_invalid_upload_size(self):

        with self.assertRaises(ValidationError):

            self.create_settings(max_file_size=0)

    def test_custom_configuration(self):

        config = self.create_settings(
            db_port=5433,
            ollama_model="llama2:7b",
            planning_timeout=120,
        )

        self.assertEqual(config.db_port, 5433)
        self.assertEqual(config.ollama_model, "llama2:7b")
        self.assertEqual(config.planning_timeout, 120)

    def test_environment_precedence(self):

        with patch.dict(
            os.environ,
            {"DB_PORT": "5433"},
            clear=True,
        ):

            config = Settings(
                _env_file=None,
                db_name="test_database",
                db_user="test_user",
                db_password="dummy_password",
            )

            self.assertEqual(config.db_port, 5433)


if __name__ == "__main__":
    unittest.main()
