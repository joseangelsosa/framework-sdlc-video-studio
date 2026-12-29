"""Localiza herramientas instaladas por los gestores del sistema."""
import os
from pathlib import Path
import sys


def refresh_windows_path():
    import winreg
    paths = [os.environ.get("PATH", "")]
    for hive, key in ((winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"),
                      (winreg.HKEY_CURRENT_USER, "Environment")):
        try:
            with winreg.OpenKey(hive, key) as handle:
                paths.append(os.path.expandvars(winreg.QueryValueEx(handle, "Path")[0]))
        except OSError:
            pass
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft/WinGet/Packages"
    if base.is_dir():
        for package in base.glob("Gyan.FFmpeg*"):
            paths.extend(str(executable.parent) for executable in package.rglob("ffmpeg.exe"))
    os.environ["PATH"] = os.pathsep.join(paths)


def refresh_tool_path():
    if sys.platform == "win32":
        refresh_windows_path()
    elif sys.platform == "darwin":
        paths = [str(path) for path in (Path("/opt/homebrew/bin"), Path("/usr/local/bin")) if path.is_dir()]
        os.environ["PATH"] = os.pathsep.join([os.environ.get("PATH", ""), *paths])
