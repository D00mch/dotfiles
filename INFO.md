# Dotfiles

This repository contains personal macOS-oriented dotfiles, bootstrap scripts, and small helper utilities for shell, editor, terminal, keyboard, window-management, keyboard-driven mouse control, and browser/PDF workflows.

## Note for LLM

Keep this file updated whenever top-level details change.
If you are not sure about something, leave a note for other developers to review.

### Repository principles

- This is a config-and-bootstrap repository, not an application or library.
- Prefer narrow, tool-specific edits over broad cleanup. Personal keybindings and workflow choices are intentional.
- Preserve machine-specific assumptions unless the requested change is explicitly about setup portability.
- `./first_init.sh` uses its own directory as the dotfiles repo path (or accepts an explicit first argument), installs packages, removes existing `~/.zshenv` and `~/.zshrc`, then delegates home-directory symlink setup to `init.sh` and stops if it fails. Oh My Zsh installation is unattended; open a new terminal afterward.
- `first_init.sh` adds Homebrew's `shellenv` to `~/.zprofile` only when absent. Keep login-shell setup limited to environment variables; Oh My Zsh and completion initialize once from `.zshrc`.
- `init.sh` symlinks most files into `$HOME` and `~/.config`, but copies `~/.config/zathura`. Repeated runs reuse correct links and stop at conflicting paths without replacing them. Repository paths may be relative or contain spaces.
- WezTerm expects `Terminess Nerd Font`; `first_init.sh` installs the Homebrew cask for it.
- In local Neovide, `Space vf` or `:Font` opens the font picker next to the `Space vc` theme picker. Font and size are saved in `~/.local/state/neovide/config.toml`, through the `~/.config/neovide` symlink, and hot-reloaded by all Neovide windows; leave Neovim's `guifont` unset to retain VictorMono's Oblique styles. `Cmd +` / `Cmd -` resize, and `,sd` restores the selected font's preset size. Bootstrap installs Terminess, VictorMono (including Oblique styles), Maple Mono NF, Hack, JetBrainsMonoNL, and Iosevka Mono/Propo. Install Terminalia separately from its [official repository](https://github.com/StefanPeev/Terminalia/tree/main/fonts); the preset uses Terminess as an icon fallback.
- `scripts/setup-neovide.sh` (called by `init.sh`) seeds the local Neovide config from the repository template and links the config directory to local state. It preserves existing state, restores a missing config file, and migrates the old repository symlink. `XDG_CONFIG_HOME` and `XDG_STATE_HOME` override the respective roots; `NEOVIDE_CONFIG` still overrides the config file. `deinit.sh` removes the symlink and keeps the saved preferences.
- In Neovim and Neovide, `Space vc` or `:Theme` saves the selected theme and background separately for system light/dark mode under Neovim's state directory (`theme-light` / `theme-dark`). Choices survive restarts and other windows pick them up on focus. Automatic mode switching remains enabled; missing themes fall back to the Suannhai defaults.
- `first_init.sh` installs Node, Python, and Homebrew's Tree-sitter CLI, then runs `scripts/setup-nvim.lua` to restore pinned plugins, parsers, and Mason tools. The editor setup can be rerun independently after linking the checkout with `init.sh`.
- `first_init.sh` seeds a missing Karabiner config from the tracked JSON, with local device entries and telemetry hooks omitted. It opens Karabiner and Neru and installs MacShot. `scripts/setup-macshot.py` merges the preset into MacShot's preferences and opens the app. The preset assigns F18 to Quick Capture and F19 to Record Area for `;c` and `;v`.
- `deinit.sh` removes links only when their targets match this checkout or Neovide's local state directory (including the legacy Neovide link to this checkout). It preserves other links, regular files, copied config directories, and saved preferences.
- Treat generated or stateful directories carefully, especially `.config/nvim/data/` and `.config/karabiner/automatic_backups/`.
- Alfred's shared preferences live in `alfred/Alfred.alfredpreferences`. Connect them through Alfred's Advanced preferences by selecting `alfred/`; `init.sh` does not switch Alfred's active bundle. Machine preferences, personal workflow configuration and Python cache are ignored. Licenses and history databases are not exported. The `minivnc` workflow resolves its address from the local `mini` SSH alias.
- `happ/ru-direct.json` is a portable Happ routing profile. Import it through the Server List routing menu using the command in `README.md`. Keep VPN server configs and subscription URLs in Happ's local storage.
- `scripts/setup-veil.py --check` reads saved Veil settings and local Tailscale DNS while Veil is open. Quit Veil for changes. `--tun` sets FakeIP and IPv4-only DNS without changing routes. `--chatgpt-tun` also prioritizes OpenAI domains. Only `--disable-tailscale-dns` changes Tailscale, independently of the Veil backup. `--bypass-russia` adds direct `.ru` routing. A work domain adds a local SOCKS5 server and three work rules. Keep domains, stores, backups and credentials outside Git. See [Veil setup and recovery](README.md#veil).

## Project Structure

```text
.
├── first_init.sh                         # Full bootstrap for a new machine
├── init.sh                               # Symlink/copy repo files into $HOME and ~/.config
├── deinit.sh                             # Remove symlinks created by init.sh when still owned by this repo
├── README.md                             # Short human-facing overview
├── .zshenv                               # Environment setup
├── .zshrc                                # Interactive shell config
├── .wezterm.lua                          # WezTerm terminal config
├── .vimrc                                # Vim config entry point
├── .vim/                                 # Vim colors, keymaps, spell files, and local state dirs
├── .ideavimrc                            # JetBrains IdeaVim config
├── .skhdrc                               # skhd hotkey configuration
├── .clojure/                             # Clojure CLI and tool configs
├── .config/
│   ├── aerospace/                        # AeroSpace WM config and helper scripts for floating windows
│   ├── clj-kondo/                        # clj-kondo linter config
│   ├── karabiner/                        # Karabiner assets, docs, backups, and JSON config
│   ├── karabiner.edn                     # Goku source config for Karabiner generation
│   ├── macshot/                           # Portable screenshot and recording preferences
│   ├── neru/                             # Neru keyboard-driven mouse control config
│   ├── neovide/                          # Initial Neovide config template; active settings live in local state
│   ├── nvim/                             # Neovim config in Lua/Fennel, snippets, ftplugins, lockfile
│   └── zathura/                          # Zathura PDF reader config
├── scripts/
│   ├── setup-nvim.lua                    # Restore Neovim plugins, parsers, and language/debug tools
│   ├── setup-neovide.sh                  # Seed local font settings and link Neovide's config directory
│   ├── setup-macshot.py                   # Merge MacShot preferences and start the app
│   ├── setup-veil.py                      # TUN, Tailscale DNS, OpenAI and work routing
│   ├── neovide-ssh.sh                     # Local Neovide connected to remote Neovim over SSH
│   ├── darkmode/                         # Small Go utility for toggling macOS/Chrome dark mode
│   ├── darkmode.sh                       # Shell wrapper for dark mode flow
│   ├── gpt.bash                          # Wi-Fi-aware shortcut that opens ChatGPT
│   ├── karabiner-stats.py                # Local daily hotkey counts, login service, and reports
│   ├── commit_notes.sh                   # Commit helper script
│   └── clj_scripts/                      # Standalone Clojure utilities/projects
├── resources/
│   ├── gpt/prompts.csv                   # Prompt-related data
│   ├── keyboard_data/                    # Keyboard SVG, annotated KLE JSON, renderer, and firmware layouts
│   └── Alien_Ship_bg_vert_images/        # Bundled image assets
├── alfred/                               # Shared Alfred preferences and workflows; select as preferences folder
├── happ/                                 # Importable .ru routing profile
├── sioyek/                               # Sioyek PDF reader config
├── vimium-c/                             # Exported Vimium C browser config
├── idea/settings.zip                     # IntelliJ IDEA exported settings
├── android_studio/settings.zip           # Android Studio exported settings
└── .github/workflows/gitlab_sync.yml     # Mirrors pushes/deletes to GitLab
```
