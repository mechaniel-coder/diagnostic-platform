import json
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

from app.main import app

LICENSE_KEY = "DP26-TEST-KEY0-0000-0000-0000"
LICENSE_FILE = ROOT / f"license_{LICENSE_KEY[:8]}.json"


@pytest.fixture(scope="session", autouse=True)
def ensure_test_license():
    license_data = {
        "license_key": LICENSE_KEY,
        "license_data": {
            "license_id": "TESTKEY0000000000",
            "product_code": "DP26",
            "customer_email": "test@example.com",
            "plan": "premium_technician",
            "features": {
                "remote_access": True,
                "command_execution": True,
                "report_export": True,
                "team_management": True,
                "admin_console": True,
                "api_access": True
            }
        },
        "signature": "",
        "version": "1.0"
    }

    LICENSE_FILE.write_text(json.dumps(license_data, indent=2), encoding="utf-8")
    yield
    if LICENSE_FILE.exists():
        LICENSE_FILE.unlink()


@pytest.fixture()
def client():
    return TestClient(app)


@pytest.fixture()
def auth_headers():
    return {"X-License-Key": LICENSE_KEY}
