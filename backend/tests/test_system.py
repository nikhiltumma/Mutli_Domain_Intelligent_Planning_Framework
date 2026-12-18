
import unittest
from unittest.mock import patch

from fastapi.routing import APIRoute

from app.main import app
from app.health import get_readiness
from app.api.system import router as system_router
from app.api.system import (
    root,
    health_check,
    readiness_check,
)


class TestSystem(unittest.TestCase):

    def test_root(self):
        self.assertEqual(
            root(),
            {"message": "AI Digital Twin API is running"}
        )

    def test_health(self):
        self.assertEqual(
            health_check(),
            {"status": "healthy"}
        )

    def test_readiness_scenarios(self):

        scenarios = [
            (True, True, "ready"),
            (True, False, "not_ready"),
            (False, True, "not_ready"),
            (False, False, "not_ready"),
        ]

        for db, ai, expected in scenarios:

            with self.subTest(db=db, ai=ai):

                with patch(
                    "app.health.check_database",
                    return_value=db
                ), patch(
                    "app.health.check_ollama",
                    return_value=ai
                ):

                    result = get_readiness()

                    self.assertEqual(
                        result["status"],
                        expected
                    )

    def test_readiness_http_200(self):

        with patch(
            "app.api.system.get_readiness",
            return_value={"status": "ready"}
        ):
            response = readiness_check()

            self.assertEqual(response.status_code, 200)

    def test_readiness_http_503(self):

        with patch(
            "app.api.system.get_readiness",
            return_value={"status": "not_ready"}
        ):
            response = readiness_check()

            self.assertEqual(response.status_code, 503)

   
    def test_system_router_registration(self):

        expected_paths = {"/", "/health", "/ready"}

        # Verify system router definitions
        routes = [
            route for route in system_router.routes
            if isinstance(route, APIRoute)
        ]

        self.assertEqual(len(routes), 3)

        self.assertEqual(
            {route.path for route in routes},
            expected_paths
        )

        # Verify endpoint ownership
        for route in routes:
            self.assertEqual(
                route.endpoint.__module__,
                "app.api.system"
            )

            self.assertEqual(route.methods, {"GET"})

        # Verify registration in the application
        openapi_paths = app.openapi()["paths"]

        for path in expected_paths:
            self.assertIn(path, openapi_paths)
            self.assertIn("get", openapi_paths[path])

        # Verify no original system routes remain
        # directly registered in main.py
        direct_routes = [
            route for route in app.routes
            if isinstance(route, APIRoute)
            and route.path in expected_paths
            and route.endpoint.__module__ == "app.main"
        ]

        self.assertEqual(len(direct_routes), 0)



if __name__ == "__main__":
    unittest.main()
