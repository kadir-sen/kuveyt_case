import atexit
import os
import shutil
import sys
import tempfile
from pathlib import Path


PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

TEST_DB_DIR = Path(tempfile.mkdtemp(prefix="ai-solution-platform-tests-"))
TEST_DB_PATH = TEST_DB_DIR / "test_app.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_PATH}"


@atexit.register
def cleanup_test_db() -> None:
    shutil.rmtree(TEST_DB_DIR, ignore_errors=True)
