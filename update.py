import json
import os
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
API = os.environ.get("GITHUB_API_URL", "https://api.github.com")
REQUIRED = ("Author", "Name", "InternalName", "AssemblyVersion", "Description", "DalamudApiLevel")


def fetch(url, api=False):
    request = urllib.request.Request(url, headers={"User-Agent": "dalamud-plugin-list"})
    token = os.environ.get("GITHUB_TOKEN")
    if api and token:
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8-sig"))


def build_entry(repo):
    release = fetch(f"{API}/repos/{repo}/releases/latest", api=True)
    assets = {asset["name"]: asset["browser_download_url"] for asset in release["assets"]}
    if "latest.zip" not in assets:
        raise ValueError("the latest release has no latest.zip")
    manifests = [url for name, url in assets.items() if name.endswith(".json")]
    if len(manifests) != 1:
        raise ValueError(f"expected one .json file in the latest release, found {len(manifests)}")
    entry = fetch(manifests[0])
    missing = [key for key in REQUIRED if not entry.get(key)]
    if missing:
        raise ValueError(f"the manifest is missing {', '.join(missing)}")
    published = datetime.fromisoformat(release["published_at"].replace("Z", "+00:00"))
    entry["LastUpdate"] = int(published.timestamp())
    entry["Changelog"] = release.get("body") or ""
    for link in ("DownloadLinkInstall", "DownloadLinkUpdate", "DownloadLinkTesting"):
        entry[link] = assets["latest.zip"]
    return entry


def main():
    output = ROOT / "pluginmaster.json"
    previous = json.loads(output.read_text(encoding="utf-8")) if output.exists() else []
    by_url = {entry.get("RepoUrl", "").lower(): entry for entry in previous}
    entries, failed = [], False
    for line in (ROOT / "plugins.txt").read_text(encoding="utf-8").splitlines():
        repo = line.strip()
        if not repo:
            continue
        try:
            entries.append(build_entry(repo))
            print(f"{repo}: {entries[-1]['AssemblyVersion']}")
        except Exception as error:
            failed = True
            print(f"::error::{repo}: {error}")
            old = by_url.get(f"https://github.com/{repo}".lower())
            if old:
                entries.append(old)
    output.write_text(json.dumps(entries, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
