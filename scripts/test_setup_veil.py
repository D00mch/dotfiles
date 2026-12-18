"""Exercise setup-veil.py with an isolated home directory."""

import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("setup-veil.py")


class VeilTest(unittest.TestCase):
    def setUp(self):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.env = dict(os.environ, HOME=home.name)
        self.path = Path(home.name) / "Library/Application Support/XrayClient/store.json"
        self.path.parent.mkdir(parents=True)
        self.provider = dict(name="Provider", hasStoredURL=True, servers=[dict(id="vpn")])
        self.other = dict(name="Direct", domains=["org"], target="direct", enabled=True)
        self.store = dict(subscriptions=[self.provider], settings=dict(
            lastSelectedServerID="vpn", routingPreset="custom", customRules=[self.other]))
        self.path.write_text(json.dumps(self.store))

    def apply(self, *args, domain="Example.org", check=True):
        command = [sys.executable, SCRIPT] + ([domain] if domain else [])
        return subprocess.run([*command, *args], env=self.env,
                              text=True, capture_output=True, check=check)

    def test_work_mac_needs_no_ssh_server(self):
        self.store["settings"]["socksPort"] = 18080
        self.path.write_text(json.dumps(self.store))
        self.apply("--bypass-russia", domain=None)
        result = self.path.read_bytes()
        store = json.loads(result)
        self.assertEqual(store["subscriptions"], self.store["subscriptions"])
        self.assertEqual(store["settings"]["routingPreset"], "bypassRussia")
        other, ru = store["settings"]["customRules"]
        self.assertEqual(other, self.other)
        self.assertEqual((ru["domains"], ru["target"], ru["enabled"]), (["domain:ru"], "direct", True))
        self.assertEqual((ru["network"], ru["port"]), ("", ""))
        self.apply("--bypass-russia", domain=None)
        self.assertEqual(self.path.read_bytes(), result)

    def test_priority_and_repeat_install(self):
        original = self.path.read_bytes()
        self.apply()
        result = self.path.read_bytes()
        store = json.loads(result)
        provider, manual = store["subscriptions"]
        self.assertEqual(provider, self.provider)
        server, = manual["servers"]
        self.assertEqual((server["proto"], server["address"], server["port"]), ("socks", "127.0.0.1", 18080))
        settings = store["settings"]
        self.assertEqual(settings["lastSelectedServerID"], "vpn")
        self.assertEqual(settings["routingPreset"], "custom")
        direct, ssh, block, other = settings["customRules"]
        self.assertEqual(other, self.other)
        self.assertEqual((direct["domains"], direct["target"]), (["full:mm.example.org"], "direct"))
        self.assertEqual(ssh["domains"], ["domain:example.org"])
        self.assertEqual((ssh["target"], ssh["network"], ssh["port"]), ("server:" + server["id"], "tcp", "443"))
        self.assertEqual((block["domains"], block["target"], block["port"]), (ssh["domains"], "block", ""))
        self.apply()
        self.assertEqual(self.path.read_bytes(), result)
        backup, = self.path.parent.glob("*.bak")
        self.assertEqual(backup.read_bytes(), original)
        for path in (self.path, backup):
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)

    def test_ssh_rules_take_priority_over_ru_on_repeat(self):
        self.apply("--bypass-russia", domain="Example.ru")
        result = self.path.read_bytes()
        direct, ssh, block, other, ru = json.loads(result)["settings"]["customRules"]
        self.assertEqual(direct["domains"], ["full:mm.example.ru"])
        self.assertEqual(ssh["domains"], ["domain:example.ru"])
        self.assertEqual(block["target"], "block")
        self.assertEqual(other, self.other)
        self.assertEqual(ru["domains"], ["domain:ru"])
        self.apply("--bypass-russia", domain=None)
        self.apply("--bypass-russia", domain="Example.ru")
        self.assertEqual(self.path.read_bytes(), result)

    def test_running_app_and_port_conflict_leave_store_untouched(self):
        with self.path.with_name("instance.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assertIn("Quit Veil", self.apply(check=False).stderr)
            self.assertEqual(json.loads(self.path.read_bytes()), self.store)
        self.store["settings"]["socksPort"] = 18080
        self.path.write_text(json.dumps(self.store))
        self.assertNotEqual(self.apply(check=False).returncode, 0)
        self.assertEqual(json.loads(self.path.read_bytes()), self.store)
        self.assertFalse(list(self.path.parent.glob("*.bak")))

    def test_conflicting_manual_server_is_preserved(self):
        other = dict(name="Example SSH", proto="socks", address="192.0.2.1", port=18080)
        self.store["subscriptions"].append(dict(name="Manual", servers=[other]))
        self.path.write_text(json.dumps(self.store))
        self.assertIn("Another manual server", self.apply(check=False).stderr)
        self.assertEqual(json.loads(self.path.read_bytes()), self.store)


if __name__ == "__main__":
    unittest.main()
