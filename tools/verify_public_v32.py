"""Compare all public pages and key media with this checked-out version."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import urllib.request


HOSTS = (
    "https://07-je-grok-love-personal-20260928.github.io/three-ecumenical-creeds-study-continental-GROKstudy/",
    "https://three-ecumenical-creeds-continental-20261201-v32-grokstudy.surge.sh/",
    "https://three-ecumenical-creeds-continental-20261201-v32-grokstudy.netlify.app/",
)
ASSETS = ("assets/reading-v32.css", "assets/reading-v32.js", "assets/t120.js", "assets/t102.js",
          "assets/geo/ni-m.svg", "assets/geo/ap.svg", "assets/geo/at-m.svg",
          "assets/creed-cities.mp4", "assets/creed-cities.webp")


def get_bytes(url):
    with urllib.request.urlopen(url, timeout=20) as response:
        return response.status, response.read()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output")
    args = parser.parse_args()
    files = [""] + sorted(path.name for path in Path(".").glob("*.html")) + list(ASSETS)
    expected = {name: Path(name or "index.html").read_bytes() for name in files}

    def verify(pair):
        host, name = pair
        status, received = get_bytes(host + name)
        local = expected[name]
        if not name.endswith((".mp4", ".webp")):
            received, local = (part.replace(b"\r\n", b"\n") for part in (received, local))
        return {"url": host + name, "status": status, "matches": received == local,
                "sha256": hashlib.sha256(received).hexdigest()}

    with ThreadPoolExecutor(max_workers=7) as pool:
        entries = list(pool.map(verify, ((host, name) for host in HOSTS for name in files)))
    failures = [entry for entry in entries if entry["status"] != 200 or not entry["matches"]]
    report = {"hosts": list(HOSTS), "resourcesPerHost": len(files), "entries": entries, "failures": failures}
    if args.output:
        Path(args.output).write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    assert not failures, failures
    print(f"Verified {len(HOSTS)} hosts, {len(files)} resources each")


if __name__ == "__main__":
    main()
