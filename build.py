"""Build a standalone program with PyInstaller, and also add a Windows installer.

Runs both on desctop and in GitHub Actions:
   python build.py compiles only the program to dist/Laguppstallning
   python build.py --installer also creates the installer to dist/Laguppstallning-<version>-setup.exe

The version is taken from the git tag with git secribe and is written to VERSION_FILE
The installer needs Inno Setup (https://jrsoftware.org/isinfo.php).
"""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

import PyInstaller.__main__

# --- Anpassa efter projektet ---
APP_NAME = "Laguppstallning"
ENTRY_POINT = "main.py"
VERSION_FILE = Path("_version.py")
MIGRATIONS_DIR = "database/migration/scripts"
ICON_WINDOWS = "resources/icon.ico"
ICON_MAC = "resources/icon.icns"
WINDOW_ICON = "resources/icon.png"
INSTALLER_SCRIPT = Path("installer.iss")

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"

def git_version() -> str:
    """
    Get the closest git tag by calling 'git describe --tags --always --dirty' in a subprocess.
    :return: The version number for the program. -dirty is shown with uncommited changes.
    """
    try:
        out = subprocess.run(
            ["git", "describe", "--tags", "--always", "--dirty"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "okand"
    return out.removeprefix("v")

def check_inputs() -> None:
    """
    Check that all is in place or else abort
    :return:
    """
    icon = ICON_WINDOWS if sys.platform == "win32" else ICON_MAC
    missing = [p for p in (ENTRY_POINT, MIGRATIONS_DIR, icon, WINDOW_ICON) if not Path(p).exists()]
    if missing:
        sys.exit("'Missing': " + ", ".join(missing))


def add_data(path: str) -> list[str]:
    """
    Add a file or folder to build and place it in the same place as in the repo
    :param path: A path to a file or folder
    :return: A --add-data command for the build
    """
    dest = path if Path(path).is_dir() else str(Path(path).parent)
    return ["--add-data", f"{path}{os.pathsep}{dest}"]


def verify_build() -> None:
    """
    Verify tha everything is in place and that the test data did not get added to the build
    :return: None, but sys.exit if anything went wrong
    """
    files = list(DIST.rglob("*"))
    if any(p.name == ".data" for p in files):
        sys.exit("Error: .data has been added to the build!")
    migrations = Path(MIGRATIONS_DIR).name
    if not any(p.suffix == ".sql" and p.parent.name == migrations for p in files):
        sys.exit("Error: the migration scripts are missing!")
    if not any(p.name == Path(WINDOW_ICON).name for p in files):
        sys.exit("Fel: the windows icon is missing!")
    print("Check OK: migration and icon is in the build and .data is missing.")

def find_iscc() -> str | None:
    """
    Search for the Inno Setup compilator
    :return: The search path for the Inno Setup compilator
    """
    if found := shutil.which("iscc"):
        return found
    roots = [os.environ.get(v) for v in ("ProgramFiles(x86)", "ProgramFiles")]
    if local := os.environ.get("LOCALAPPDATA"):
        roots.append(str(Path(local) / "Programs"))
    for root in filter(None, roots):
        for candidate in sorted(Path(root).glob("Inno Setup */ISCC.exe"), reverse=True):
            return str(candidate)
    return None


def build_installer(version: str) -> None:
    if sys.platform != "win32": # Check the OS
        sys.exit("The installer can only run on Windows.")
    iscc = find_iscc()
    if not iscc:
        sys.exit("Could not find Inno Setup (ISCC.exe). Install it and try again.")
    subprocess.run([iscc, f"/DMyAppVersion={version}", str(INSTALLER_SCRIPT)], check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--installer", action="store_true", help="Also build the windows installer.")
    args = parser.parse_args()

    os.chdir(ROOT)
    check_inputs()

    version = git_version()
    VERSION_FILE.write_text(f'__version__ = "{version}"\n', encoding="utf-8")
    print(f"Building {APP_NAME} {version}")

    # Make the version available to the next steps in GitHub Actions
    if gh_output := os.environ.get("GITHUB_OUTPUT"):
        with open(gh_output, "a", encoding="utf-8") as f:
            f.write(f"version={version}\n")

    PyInstaller.__main__.run([
        ENTRY_POINT,
        "--name", APP_NAME,
        "--windowed",      # No console window
        "--noconfirm",
        "--clean",
        "--icon", ICON_WINDOWS if sys.platform == "win32" else ICON_MAC,
        *add_data(MIGRATIONS_DIR),
        *add_data(WINDOW_ICON),
    ])
    verify_build()

    if args.installer:
        build_installer(version)


if __name__ == "__main__":
    main()
