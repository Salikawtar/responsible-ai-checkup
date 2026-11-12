from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_folders_exist():
    for name in ["app", "rules", "data", "tests"]:
        assert (ROOT / name).is_dir()
