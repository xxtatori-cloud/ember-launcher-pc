#!/usr/bin/env python3
"""Downloads the pinned Minecraft version's client files (version JSON, client jar, libraries,
server jar) from Mojang's public CDN into a launcher-like folder, so that
`horizon-prepare compile-exporters --prepare` can import them in CI."""
import hashlib
import json
import pathlib
import sys
import time
import urllib.request

# Mojang's own 26.3 version JSON that research-lock.json pins (Mojang republished the file
# since; the newer one has another asset index).
PINNED_MANIFEST = "https://piston-meta.mojang.com/v1/packages/11f1aefe473eefba0af62e3286c33b692807b2eb/26.3.json"


def get(url, dest=None, sha1=None):
    last = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "EmberLauncherCI/1.0"})
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read()
            if sha1 and hashlib.sha1(data).hexdigest() != sha1:
                raise ValueError(f"checksum mismatch for {url}")
            if dest is not None:
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
            return data
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(3 * (attempt + 1))
    raise last


def main():
    root = pathlib.Path(sys.argv[1])
    version = sys.argv[2]
    try:
        raw = get(PINNED_MANIFEST)
    except Exception:  # noqa: BLE001
        meta = json.loads(get("https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"))
        url = next((v["url"] for v in meta["versions"] if v["id"] == version), None)
        if not url:
            raise SystemExit(f"version {version} is not in Mojang's manifest")
        raw = get(url)
    manifest = json.loads(raw)
    d = root / "versions" / version
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{version}.json").write_bytes(raw)
    downloads = manifest["downloads"]
    get(downloads["client"]["url"], d / f"{version}.jar", downloads["client"]["sha1"])
    get(downloads["server"]["url"], root / "server.jar", downloads["server"]["sha1"])
    count = 0
    for lib in manifest.get("libraries", []):
        art = (lib.get("downloads") or {}).get("artifact")
        if not art or not art.get("url"):
            continue
        get(art["url"], root / "libraries" / art["path"], art.get("sha1"))
        count += 1
    print(f"downloaded Minecraft {version}: client, server, {count} libraries")


if __name__ == "__main__":
    main()
