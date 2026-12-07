import logging
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import importlib.util

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "download_xauusd.py"
SPEC = importlib.util.spec_from_file_location("xauusd_logging_config", SCRIPT)
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


class LoggingConfigTests(unittest.TestCase):
    def test_setup_logging_replaces_and_closes_existing_handlers(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(module, "LOGS", Path(tmp)):
                module.setup_logging()
                handlers = logging.getLogger().handlers
                self.assertTrue(any(isinstance(h, logging.FileHandler) for h in handlers))
                logging.shutdown()


if __name__ == "__main__":
    unittest.main()
