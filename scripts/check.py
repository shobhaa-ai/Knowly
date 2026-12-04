import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CHECKS = [
    ("Ruff lint", [sys.executable, "-m", "ruff", "check", "."]),
    (
        "Ruff format",
        [sys.executable, "-m", "ruff", "format", "--check", "."],
    ),
    ("Pytest", [sys.executable, "-m", "pytest", "-q"]),
]


def main() -> int:
    failed_checks = []

    for name, command in CHECKS:
        print(f"\n{'=' * 60}\n{name}\n{'=' * 60}", flush=True)

        result = subprocess.run(command, cwd=ROOT, check=False)

        if result.returncode != 0:
            failed_checks.append(name)

    print(f"\n{'=' * 60}")

    if failed_checks:
        print("QUALITY CHECKS FAILED:")
        for check in failed_checks:
            print(f"  - {check}")
        return 1

    print("ALL QUALITY CHECKS PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
