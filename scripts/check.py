"""Check moocp-plugins.json. Reads plugin metadata from GitHub, never runs plugin code."""

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
MAX_BYTES = 1_000_000


def check_list(data, schema):
    errors = [
        f"{'/'.join(map(str, e.absolute_path)) or 'Datei'}: {e.message}"
        for e in Draft202012Validator(schema).iter_errors(data)
    ]
    if errors:
        return errors
    for key in ("kurzname", "repository"):
        seen = set()
        for plugin in data["plugins"]:
            value = plugin[key].lower()
            if value in seen:
                errors.append(f"{key} doppelt: {plugin[key]}")
            seen.add(value)
    return errors


def entries_to_verify(data, base):
    """New or changed entries, except recalls or discontinuations of a known plugin.

    Those must go through even if the plugin repository is gone or broken.
    """
    old = {(p["kurzname"], p["repository"]): p for p in base.get("plugins", [])}
    result = []
    for plugin in data["plugins"]:
        before = old.get((plugin["kurzname"], plugin["repository"]))
        if before == plugin:
            continue
        if before and ("rueckrufe" in plugin or "eingestellt" in plugin):
            continue
        result.append(plugin)
    return result


def fetch_json(url):
    headers = {"Accept": "application/json", "User-Agent": "moocp-plugins-check"}
    token = os.environ.get("GITHUB_TOKEN")
    # The token goes to the API only, never along with a download redirect.
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
        return json.loads(response.read(MAX_BYTES))


def check_repository(plugin, fetch=fetch_json):
    kurzname = plugin["kurzname"]
    api = f"https://api.github.com/repos/{plugin['repository']}"
    try:
        repo = fetch(api)
        if repo.get("private"):
            return ["Repository ist nicht öffentlich"]
        errors = []
        if not repo.get("license"):
            errors.append("keine Lizenz erkannt")
        if not repo.get("has_issues"):
            errors.append("Issues sind ausgeschaltet")
        if not fetch(f"{api}/private-vulnerability-reporting").get("enabled"):
            errors.append("private Meldung von Sicherheitslücken ist ausgeschaltet")
        assets = {a["name"]: a["browser_download_url"] for a in fetch(f"{api}/releases/latest")["assets"]}
        archives = [n for n in assets if n.endswith(".moocp")]
        # One archive for all systems, or one per system.
        name = re.compile(rf"{kurzname}_((windows|macos|linux)_(x64|arm64)_)?[0-9][0-9A-Za-z.+-]*\.moocp")
        if not any(name.fullmatch(n) for n in archives):
            errors.append(
                f"neuestes Release enthält kein Archiv {kurzname}_<version>.moocp "
                f"oder {kurzname}_<system>_<arch>_<version>.moocp"
            )
        errors += [f"zu {n} fehlt {n}.sha256" for n in archives if f"{n}.sha256" not in assets]
        if "plugin.json" not in assets:
            errors.append("neuestes Release enthält keine einzelne plugin.json")
        else:
            found = fetch(assets["plugin.json"]).get("kurzname")
            if found != kurzname:
                errors.append(f"plugin.json nennt den Kurznamen {found!r} statt {kurzname!r}")
        return errors
    except urllib.error.HTTPError as error:
        return [f"{error.url} antwortet mit {error.code} (öffentlich? Release vorhanden?)"]
    except (urllib.error.URLError, ValueError) as error:
        return [f"Abruf oder JSON fehlerhaft: {error}"]


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="earlier list; new or changed entries are verified on GitHub")
    args = parser.parse_args()

    data = load(ROOT / "moocp-plugins.json")
    errors = check_list(data, load(ROOT / "moocp-plugins.schema.json"))
    if not errors and args.base:
        for plugin in entries_to_verify(data, load(args.base)):
            print(f"Prüfe {plugin['repository']} …")
            errors += [f"{plugin['kurzname']}: {e}" for e in check_repository(plugin)]

    for error in errors:
        print(f"Fehler: {error}", file=sys.stderr)
    if not errors:
        print(f"In Ordnung: {len(data['plugins'])} Einträge")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
