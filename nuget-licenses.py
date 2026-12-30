"""Collect attribution and license files only for the published NuGet packages."""

import json
from pathlib import Path
import shutil
import sys
import xml.etree.ElementTree as ET

deps = json.loads(Path("publish/v2rayN.deps.json").read_text())
packages = Path(sys.argv[1])
output = Path("nuget-licenses")
output.mkdir(exist_ok=True)
with (output / "NOTICE").open("w") as notice:
    for key, info in sorted(deps["libraries"].items()):
        if info["type"] != "package":
            continue
        folder = packages / info["path"]
        meta = ET.parse(next(folder.glob("*.nuspec"))).find("{*}metadata")
        print(key, "https://www.nuget.org/packages/" + key, file=notice)
        for tag in ("authors", "copyright", "license"):
            value = meta.findtext("{*}" + tag)
            if value:
                print(value, file=notice)
        print(file=notice)
        for item in folder.iterdir():
            if item.is_file() and item.name.lower().startswith(("license", "notice", "third-party")):
                shutil.copyfile(item, output / (key.replace("/", "-") + "-" + item.name))
