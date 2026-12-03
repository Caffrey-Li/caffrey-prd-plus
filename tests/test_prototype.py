import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / 'skills' / 'caffrey-prototype' / 'scripts' / 'check_prototype.py'
TEMPLATE = ROOT / 'skills' / 'caffrey-prototype' / 'assets' / 'template.html'
EXAMPLE = ROOT / 'examples' / 'prototype-interactive-lite-filter.html'


def run(path: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(CHECK), str(path)], capture_output=True, text=True, timeout=180)


class PrototypeTest(unittest.TestCase):
    def test_example_passes(self):
        r = run(EXAMPLE)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_template_reports_placeholder(self):
        r = run(TEMPLATE)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('【需求名称】', r.stdout)

    def test_example_uses_unchanged_framework(self):
        def framework(p: Path) -> str:
            t = p.read_text(encoding='utf-8')
            css = t.split('/* ===== 框架开始：样式 ===== */')[1].split('/* ===== 框架结束：样式 ===== */')[0]
            js = t.split('/* ===== 框架开始：运行脚本，不要修改 ===== */')[1].split('/* ===== 框架结束 ===== */')[0]
            return css + js
        self.assertEqual(framework(EXAMPLE), framework(TEMPLATE))


if __name__ == '__main__':
    unittest.main()
