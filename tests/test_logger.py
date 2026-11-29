import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class LoggerTest(unittest.TestCase):
    def test_log_streams(self):
        logger = Path(__file__).resolve().parents[1] / 'videodl/modules/utils/logger.py'
        script = """
import runpy
import sys
import types

platformdirs = types.ModuleType('platformdirs')
platformdirs.user_log_dir = lambda *args, **kwargs: sys.argv[2]
sys.modules['platformdirs'] = platformdirs

prettytable = types.ModuleType('prettytable')
prettytable.PrettyTable = object
sys.modules['prettytable'] = prettytable

logger = runpy.run_path(sys.argv[1])['LoggerHandle']
logger.info('Valid downloads')
logger.warning('warning marker')
logger.error('error marker')
logger.info('file only', disable_print=True)
"""
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run([sys.executable, '-c', script, str(logger), directory],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            log = (Path(directory) / 'videodl.log').read_text(encoding='utf-8')
        for marker, stdout_count, stderr_count in [('Valid downloads', 1, 0), ('warning marker', 1, 0),
                                                   ('error marker', 0, 1), ('file only', 0, 0)]:
            self.assertEqual(result.stdout.count(marker), stdout_count, marker)
            self.assertEqual(result.stderr.count(marker), stderr_count, marker)
            self.assertEqual(log.count(marker), 1, marker)
