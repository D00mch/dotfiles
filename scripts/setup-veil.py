#!/usr/bin/env python3
"""Configure ChatGPT Remote Control, direct .ru routing and work SSH in Veil."""

import argparse
import fcntl
import json
import re
import tempfile
import uuid
from pathlib import Path


PORT = 18080
OPENAI = ["domain:chatgpt.com", "domain:openai.com", "domain:oaistatic.com", "domain:oaiusercontent.com"]


def new_id():
    return str(uuid.uuid4()).upper()


def ssh_server(subscriptions, name):
    # A subscription with its URL in Keychain also has no URL in store.json.
    manual = next((s for s in subscriptions if s.get("url") is None and not s.get("hasStoredURL")), None)
    if manual is None:
        manual = dict(id=new_id(), name="Manual", servers=[], autoUpdate=True, isCollapsed=False)
        subscriptions.append(manual)

    endpoint = dict(proto="socks", address="127.0.0.1", port=PORT, network="tcp", security="none")
    for server in manual["servers"]:
        if server["name"].casefold() != name.casefold():
            continue
        if (not endpoint.items() <= server.items() or server.get("socksVersion", "5") != "5"
                or server.get("username") or server.get("password")):
            raise SystemExit(f"Another manual server already uses the name {name}.")
        return server["id"]

    server = dict(id=new_id(), name=name, allowInsecure=False, **endpoint)
    manual["servers"].append(server)
    return server["id"]


def configure(store, domain, bypass_russia, chatgpt_tun=False):
    settings = store["settings"]
    remaining = settings.get("customRules", []).copy()

    def rule(name, domains, target, network="", port=""):
        previous = next((r for r in remaining if r.get("name", "").casefold() == name.casefold()
                         and r.get("domains") == domains), None)
        if previous:
            remaining.remove(previous)
        return dict(id=previous["id"] if previous else new_id(), name=name, enabled=True,
                    domains=domains, target=target, network=network, port=port,
                    direction="destination", ips=[], processNames=[], processPaths=[],
                    protocols=[], ruleSets=[], clashMode="", invert=False)

    rules = []
    if chatgpt_tun:
        # Both Remote Control WebSockets can ignore macOS System Proxy.
        settings["mode"] = "tun"
        settings.setdefault("dns", {}).update(enabled=True, fakeIPEnabled=True, strategy="ipv4_only")
        rules.append(rule("ChatGPT (Proxy)", OPENAI, "proxy"))
    if domain:
        if PORT in (settings.get("socksPort"), settings.get("httpPort")):
            raise SystemExit(f"Veil already uses port {PORT} for incoming connections.")
        label = domain.split(".")[0]
        domain = domain.lower()
        server = ssh_server(store["subscriptions"], f"{label} SSH")
        rules += [
            rule("Mattermost (Direct)", [f"full:mm.{domain}"], "direct"),
            rule(f"{label} SSH", [f"domain:{domain}"], f"server:{server}", "tcp", "443"),
            rule(f"{label} (Block other ports)", [f"domain:{domain}"], "block"),
        ]
    if bypass_russia:
        settings["routingPreset"] = "bypassRussia"
        # The preset uses geosite and geoip lists. Match every .ru suffix after specific rules.
        remaining.append(rule(".ru (Direct)", ["domain:ru"], "direct"))
    settings["customRules"] = rules + remaining


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("domain", nargs="?", help="Work domain to route over SSH, e.g. Example.org")
    parser.add_argument("--bypass-russia", action="store_true", help="Select Bypass Russia and route .ru directly")
    parser.add_argument("--chatgpt-tun", action="store_true",
                        help="Use system-wide TUN and IPv4-only FakeIP DNS. Route OpenAI via the selected proxy.")
    args = parser.parse_args()
    if not (args.domain or args.bypass_russia or args.chatgpt_tun):
        parser.error("Pass --chatgpt-tun, --bypass-russia or a work domain.")
    if args.domain is not None and not re.fullmatch(r"[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)+", args.domain):
        parser.error("Pass a domain such as Example.org without a scheme, port or wildcard.")

    directory = Path.home() / "Library/Application Support/XrayClient"
    path = directory / "store.json"
    if not path.is_file() or path.is_symlink():
        raise SystemExit("Open Veil, add your provider, then quit with Cmd+Q. Expected a regular store.json.")

    with (directory / "instance.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit("Quit Veil with Cmd+Q and run this command again.")

        original = path.read_bytes()
        store = json.loads(original)
        configure(store, **vars(args))
        if store == json.loads(original):
            print("Veil routing is already configured.")
            return

        with tempfile.NamedTemporaryFile(dir=directory, prefix="store.", suffix=".bak", delete=False) as backup:
            backup.write(original)
        with tempfile.TemporaryDirectory(dir=directory) as tmp:
            updated = Path(tmp) / path.name
            updated.write_text(json.dumps(store, ensure_ascii=False), encoding="utf-8")
            updated.chmod(0o600)
            updated.replace(path)
        print(f"Backup saved to {backup.name}")
        print("Open Veil and connect to your usual provider.")


if __name__ == "__main__":
    main()
