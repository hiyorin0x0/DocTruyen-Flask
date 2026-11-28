"""Chạy trực tiếp 30 bài kiểm thử Selenium mở cửa sổ Google Chrome thật (ChromeDriver) để demo trước giảng viên."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
env = os.environ.copy()
env["SELENIUM_HEADED"] = "1"

args = [sys.executable, "-m", "pytest", "tests/nhom5", "-m", "selenium", "-v"]
if len(sys.argv) > 1:
    args.extend(sys.argv[1:])

raise SystemExit(subprocess.call(args, cwd=str(ROOT), env=env))
