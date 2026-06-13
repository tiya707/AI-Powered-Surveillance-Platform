from pathlib import Path


def test_dashboard_file_exists():
    assert Path("dashboard/app.py").exists()