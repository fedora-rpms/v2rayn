"""Populate the SRPM builder from pinned archives and a flat NuGet feed."""

from concurrent.futures import ThreadPoolExecutor
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
GEO = ("https://raw.githubusercontent.com/2dust/v2rayN-core-bin/"
       "8f49772a9dd37b3e1c9d7806988c491eaf466d3b/v2rayN-linux-64/")
NUGET = "https://api.nuget.org/v3-flatcontainer/"


def inputs(spec):
    archives = {}
    for url in re.findall(r"^Source\d+:\s+(https://\S+)", spec, re.MULTILINE):
        archives[url.rsplit("/", 1)[-1]] = url.partition("#")[0]
    for line in (HERE / "sources.sha256").read_text().splitlines():
        digest, name = line.split()
        url = GEO + name if name.startswith("bin/") else archives.pop(name)
        yield name, url, digest
    if archives:
        raise ValueError(f"Missing SHA-256 for {list(archives)}")
    for line in (HERE / "nuget.lock").read_text().splitlines():
        digest, package = line.split()
        key = package.lower()
        filename = key.replace("/", ".") + ".nupkg"
        yield "nuget/" + filename, NUGET + key + "/" + filename, digest


def fetch(item):
    name, url, expected = item
    path = Path(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Optional read-only mirror for repeating local builds. Always verify its bytes.
    cache = os.getenv("V2RAYN_SOURCE_CACHE")
    if cache and (Path(cache) / path).is_file():
        shutil.copyfile(Path(cache) / path, path)
    else:
        subprocess.run(["curl", "-fsSL", "--proto", "=https", "--retry", "4",
                        "--connect-timeout", "30", "--output", name, url], check=True)
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"SHA-256 mismatch for {name}")
    print(f"Verified {name}", flush=True)


if __name__ == "__main__":
    files = list(inputs(Path(sys.argv[1]).read_text()))
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(fetch, files))
