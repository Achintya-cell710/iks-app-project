"""Regression tests for the research-only Kalnirnay 2027 fixture validator."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "validate-kalnirnay-reference.py"
FIXTURE = ROOT / "data" / "kalnirnay-2027-reference.json"


def run_validator(path: Path):
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(path)],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def test_kalnirnay_reference_fixture_passes_structural_checks():
    result = run_validator(FIXTURE)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "Rows: 9; independently verified: 0; months with entries: 1/12" in result.stdout
    assert "does not validate source-photo accuracy" in result.stdout


def test_kalnirnay_validator_rejects_duplicate_civil_dates(tmp_path):
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    duplicate = dict(data["months"][0]["entries"][0])
    duplicate["weekday"] = "शनि"
    data["months"][0]["entries"].append(duplicate)
    data["extraction_progress"]["transcribed_rows"] += 1
    bad_fixture = tmp_path / "duplicate.json"
    bad_fixture.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    result = run_validator(bad_fixture)
    assert result.returncode == 1
    assert "duplicate date 2027-01-01" in result.stdout
