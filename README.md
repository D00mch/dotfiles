## Dotfiles

- Neovim
- Vim
- IdeaVim
- Sioyek (PDF reader)
- Karabiner (key remap)
- Aerospace (vm)
- Neru (keyboard-driven mouse control)
- MacShot (screenshots and recordings)
- Alfred (shared preferences and workflows)
- Happ (`.ru` split routing)
- [Veil](#veil) (TUN with Tailscale, ChatGPT Remote Control, direct `.ru` routing and optional SSH)
- Neovide as the default app for text and source files

### Installation

```bash
cd dotfiles
./first_init.sh
```

The script uses its own directory as the repository path and creates config symlinks in your home directory. Run it as your normal user; open a new terminal when setup finishes.

### MacShot and keyboard shortcuts

`first_init.sh` installs MacShot, restores its [portable settings](.config/macshot/settings.plist), and seeds the active Karabiner rules on a fresh setup. Grant the macOS permissions requested by MacShot, Karabiner and Neru.

- Hold `;` and press `c` to copy a screenshot of an area, or `v` to start or stop recording an area.
- Hold `;` and press `s` to toggle AeroSpace resize mode. Hold both Command keys and press `s` for Neru scroll.

To reapply the MacShot preset, run `python3 scripts/setup-macshot.py` from this checkout. Reopen MacShot if the script reports that a running copy needs to reload its settings.

### Neovim setup

`first_init.sh` installs Node, Python, and the Tree-sitter CLI, then restores Neovim's pinned plugins, parsers, and Mason language/debug tools. To rerun only the editor setup after linking this checkout with `init.sh`:

```bash
nvim --headless -u NONE -l "$HOME/dotfiles/scripts/setup-nvim.lua"
```

This command skips installed Mason tools and exits with an error if setup fails. Installed binaries and editor state stay outside the repository.

### Alfred

The `alfred/Alfred.alfredpreferences` bundle contains shared preferences and four workflows.
After cloning, activate Alfred Powerpack, then open **Alfred Preferences → Advanced →
Set preferences folder…** and select this checkout's **`alfred/` directory**, which contains
the bundle. Choose **Set folder and restart Alfred** to load it. Existing settings on
the destination Mac are replaced, so back them up first if needed.

Once connected, Alfred saves shared changes directly into this checkout; use Git to
transfer them between Macs. `init.sh` does not switch the running Alfred installation.
Set the main hotkey, Clipboard History and other machine-specific options on each Mac.
See [Alfred's sync guide](https://www.alfredapp.com/help/advanced/sync/) for details.

`minivnc` resolves the `mini` host from your local SSH config, keeping its address out
of Git. `minineovide` also requires the `mini` SSH alias and expects this checkout at
`~/dotfiles` for `scripts/neovide-ssh.sh`.

The export excludes the license, history databases, machine preferences and Python
cache. Personal workflow `prefs.plist` files are ignored. Review workflow scripts,
variables and snippets for secrets before committing future changes.

### Happ

The [ru Direct profile](happ/ru-direct.json) sends `.ru` domains directly and uses the VPN by default. From this checkout, copy its import link to the macOS clipboard:

```bash
printf 'happ://routing/add/%s' "$(base64 < happ/ru-direct.json | tr -d '\n')" | pbcopy
```

In Happ, open **Server List → ⋯ → Routing → ⋯ → Import from Clipboard**. Turn on **Enable Routing**, select **ru Direct**, and reconnect if already connected. Importing again updates the profile with the same name. JSON server configs such as `OKVPN-MYW` use their own routing. [Happ routing docs](https://www.happ.su/main/dev-docs/routing)

### Veil

Add your provider in Veil. Run this from the checkout to inspect saved
settings and Tailscale DNS, even while Veil is open.

```bash
python3 scripts/setup-veil.py --check
```

**TUN with Tailscale.** Turning off [Tailscale DNS](https://tailscale.com/docs/features/magicdns)
disables MagicDNS names on this Mac. For SSH access, replace `alias` in
`ssh -G alias | grep '^hostname '` with your SSH alias and check that the
result is the remote machine's Tailscale IP.
Quit Veil with **Cmd+Q**, then run the setup command.

```bash
python3 scripts/setup-veil.py --tun --disable-tailscale-dns
```

- `--tun` selects **TUN (All Apps)** with FakeIP and IPv4-only DNS. It keeps
  existing servers and rules. IPv6-only services may become unreachable.
- `--disable-tailscale-dns` requires the `tailscale` CLI and either TUN option.
  Omit it to keep the current Tailscale settings.
- For **ChatGPT Remote Control**, replace `--tun` with `--chatgpt-tun` to also
  prioritize OpenAI domains through the selected proxy. Remote Control
  WebSockets can skip the macOS system proxy.

Reopen Veil, disconnect other full-tunnel VPNs and connect to your provider.
Keep Tailscale running. Test direct and proxied sites and any SSH aliases.
For Remote Control, check that an existing remote chat still
loads after a minute before switching the second Mac.

**If TUN is already set up but sites time out**, check `tailscale dns status`.
Tailscale can send queries to Veil's DNS server outside the tunnel.
Run `tailscale set --accept-dns=false` to let Veil handle DNS.

**Optional routing.** Run these independently or add the options to either
TUN command. Quit Veil first and reopen it afterward.

**On the work Mac** with access to internal sites, use the Bypass Russia
preset and route `.ru` domains directly through the Mac's network.

```bash
python3 scripts/setup-veil.py --bypass-russia
```

This adds no SSH server. Existing rules, including any previous SSH routes,
keep priority over the general `.ru` rule.

**On the personal Mac**, replace `Example.org` with the work domain.

```bash
python3 scripts/setup-veil.py Example.org --bypass-russia
```

The script prioritizes three work rules. `mm.example.org` goes direct.
For `example.org` and all other subdomains, Veil sends TCP 443 to the work
Mac's reverse SSH proxy on `127.0.0.1:18080` and blocks other traffic.
Run the tunnel separately from the work Mac to the personal Mac.

Omit `--bypass-russia` to keep the current routing preset. Reruns reuse the
local server and rules.

**Recovery.** Disconnect Veil and resume your working VPN. To undo a Veil
change, quit Veil and copy the exact backup printed by the script over
`store.json` in `~/Library/Application Support/XrayClient/`. Keep both files
private. If you disabled Tailscale DNS, restore it separately with
`tailscale set --accept-dns=true`. Checked with Veil 1.20.1 and Tailscale 1.104.1.

### Default text app

```bash
bash scripts/set-default-text-app.sh
```

### Deinit

```bash
cd dotfiles
bash deinit.sh
```

### Hotkey usage statistics

```bash
python3 scripts/karabiner-stats.py install
python3 scripts/karabiner-stats.py report --days 14 --all
```

New shells also have `keystats`, `keystats --all`, and `keystats --days 14 --csv`.
The login service counts Karabiner complex-rule activations and stores daily totals
in `~/.local/share/karabiner-stats/counts.sqlite3`. It stores no text or event history.
Holding a key counts once, without inflating counts from auto-repeat. Rules inside
Vim or AeroSpace modes are outside its scope. Zero means unused since installation.

Keep editing `.config/karabiner.edn` and running `goku` normally: the receiver
reattaches counting hooks within two seconds. Existing outputs and their order stay
unchanged. Changing a rule's action or conditions starts a new counter; older data
stays in the database. Requires Karabiner's `send_user_command` support (tested on 16.3).

To stop collecting and remove the hooks, run
`python3 scripts/karabiner-stats.py uninstall`. Statistics are preserved. Service
errors are in `~/.local/share/karabiner-stats/receiver.log`.

### Keyboard visualization

[![Current keyboard bindings: Command, Option, semicolon layer, Neru and AeroSpace](resources/keyboard_data/keyboard-layout.svg)](resources/keyboard_data/keyboard-layout.svg)

Based on [Karabiner / Goku](.config/karabiner.edn), [AeroSpace](.config/aerospace/aerospace.toml), and [Neru](.config/neru/config.toml). Click the image to zoom, or use the [JPG version](resources/keyboard_data/keyboard-layout.jpg).

To update the key labels, edit the [KLE layout](resources/keyboard_data/keyboard-layout.json); the mode notes live in the renderer. Regenerate the SVG with:

```bash
python3 resources/keyboard_data/render-layout.py
```

Refresh the JPG from the same SVG with `rsvg-convert` (Homebrew `librsvg`) and macOS `sips`:

```bash
rsvg-convert --background-color '#111820' --output /tmp/dotfiles-keyboard-layout.png resources/keyboard_data/keyboard-layout.svg
sips -s format jpeg -s formatOptions 95 /tmp/dotfiles-keyboard-layout.png --out resources/keyboard_data/keyboard-layout.jpg
```
