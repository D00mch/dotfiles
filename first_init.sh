#!/usr/bin/env bash

# Use this script's directory unless a repository path is supplied.
DOTFILES_PATH="$(cd "${1:-$(dirname "${BASH_SOURCE[0]}")}" && pwd -P)" || exit 1

# install oh my zsh without opening an interactive shell
sh -c "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)" "" --unattended

# prepare dotfiles (after installing zsh) 
rm -rf ~/.zshenv
rm -rf ~/.zshrc

bash "$DOTFILES_PATH/init.sh" "$DOTFILES_PATH" || exit 1

# installing brew
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
grep -qF '/opt/homebrew/bin/brew shellenv' "$HOME/.zprofile" 2>/dev/null ||
    echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> "$HOME/.zprofile"
eval "$(/opt/homebrew/bin/brew shellenv)"
# Oh My Zsh initializes completion once, from .zshrc.

# installing utilities 
brew install neovim
brew install node python tree-sitter-cli jq
brew install --cask neovide
bash "$DOTFILES_PATH/scripts/set-default-text-app.sh"
brew install --cask font-terminess-ttf-nerd-font font-victor-mono-nerd-font \
    font-maple-mono-nf font-hack-nerd-font \
    font-jetbrains-mono-nerd-font font-iosevka-nerd-font
brew install yqrashawn/goku/goku
brew install --cask nikitabobko/tap/aerospace
karabiner_config="$HOME/.config/karabiner/karabiner.json"
if [[ ! -e "$karabiner_config" && ! -L "$karabiner_config" ]]; then
    karabiner_seed="$(mktemp "${karabiner_config}.XXXXXX")" || exit 1
    if ! jq 'del(.profiles[].devices) |
        (.profiles[].complex_modifications.rules[]?.manipulators[]?.to | arrays)
        |= map(select(.send_user_command.payload.dotfiles_karabiner_stats == null))' \
        "$DOTFILES_PATH/.config/karabiner/karabiner.json" > "$karabiner_seed" ||
        ! mv -n "$karabiner_seed" "$karabiner_config"; then
        rm -f "$karabiner_seed"
        exit 1
    fi
    rm -f "$karabiner_seed"
fi
brew install --cask karabiner-elements || exit 1
open -g -a Karabiner-Elements || exit 1
brew install --cask macshot || exit 1
python3 "$DOTFILES_PATH/scripts/setup-macshot.py" || exit 1
brew install --cask alfred
brew install --cask betterdisplay
brew install java
sudo ln -sfn /opt/homebrew/opt/openjdk/libexec/openjdk.jdk /Library/Java/JavaVirtualMachines/openjdk.jdk
brew install leiningen
brew install clojure
brew install borkdude/brew/clj-kondo
brew install ripgrep
brew install wezterm
brew install go
brew install --cask google-chrome
brew install --cask sioyek
brew install pgformatter
brew install --cask vlc
brew install rust
brew install pandoc
cargo install --locked evcxr_repl # repl
brew tap y3owk1n/tap
brew install --cask y3owk1n/tap/neru || exit 1
open -g -a Neru || exit 1

nvim --headless -u NONE -l "$DOTFILES_PATH/scripts/setup-nvim.lua" || exit 1

echo "Setup finished. Open a new terminal to load your shell configuration."
