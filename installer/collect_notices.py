"""Collect license notices for the Windows installer."""
from importlib import metadata
from pathlib import Path
import shutil
import sys

destination = Path(sys.argv[1])
destination.mkdir(parents=True, exist_ok=True)
for name in ("customtkinter", "darkdetect", "packaging", "Pillow", "pyinstaller",
             "pyinstaller-hooks-contrib"):
    distribution = metadata.distribution(name)
    folder = destination / name
    folder.mkdir(exist_ok=True)
    for entry in distribution.files or ():
        if any(word in entry.name.lower() for word in ("license", "copying", "notice")):
            source = Path(distribution.locate_file(entry))
            if source.is_file():
                shutil.copy2(source, folder / entry.name)
python_license = Path(sys.base_prefix) / "LICENSE.txt"
if python_license.is_file():
    shutil.copy2(python_license, destination / "Python-LICENSE.txt")
