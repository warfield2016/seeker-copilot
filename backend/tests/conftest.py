import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["COPILOT_API_KEY"] = "test-key"
os.environ["HELIUS_RPC_URL"] = ""
os.environ["HELIUS_API_KEY"] = ""


@pytest.fixture
def client():
    from fastapi.testclient import TestClient

    from app import main

    main._rate_store.clear()
    return TestClient(main.app, headers={"X-API-Key": "test-key"})
