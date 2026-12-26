# 新しい Mac を同じ環境にする

上から順に行う。Apple シリコンの Mac を前提にしている。

## 1. Homebrew と設定の取得

```bash
xcode-select --install
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
eval "$(/opt/homebrew/bin/brew shellenv)"
brew install chezmoi
chezmoi init takamasa1999
```

`chezmoi init` は取得するだけで、設定はまだ置かない。

## 2. アプリとコマンド

[Brewfile](../Brewfile) を開き、使わない行を消してから実行する。

```bash
brew bundle --file="$(chezmoi source-path)/Brewfile"
```

設定を置く前に行う。kitty のセッションの切り替えをビルドするのに、Rust（cargo）が要るため。

## 3. 設定を置く

すでに使っている Mac では、先に `chezmoi diff` で上書きされるものを見る。

```bash
chezmoi apply
```

次も自動で行われる。

- kitty-easy-session-manager と oh-my-zsh（プラグイン2つを含む）を取得する。
- kitty のセッションの切り替えをビルドする。
- `~/.zshrc` に、共通の設定（`~/.config/zsh/common.zsh`）を読む行を足す。

## 4. macOS とアプリの設定

1. `~/.config/mac-settings/mac-defaults.bash` を実行し、ログインし直す。Dock は自動で隠れ、画面の端に寄せてもほぼ出てこなくなる。
2. [macOS の設定](macos-setup.md) の「System Settings」と「Alfred」を手で行う。
3. Alfred の検索のキー（⌘⌥Space）とテーマは Mac ごとに保存されるので、Alfred の設定画面で選び直す。クリップボードの履歴のキー（⌘⌥V）は引き継がれる。

## 5. Homebrew に無いもの

| もの | 入れ方 |
|---|---|
| Node.js | nvm を入れて `nvm install 24`。nvm の入れ方は `~/.config/mac-settings/mac-others.bash` の先頭 |
| npm のコマンド | `npm install -g @fission-ai/openspec @openai/codex @mermaid-js/mermaid-cli @googleworkspace/cli @nocobase/cli vercel repomix doctoc docsify-cli yarn` |
| Claude Code | `curl -fsSL https://claude.ai/install.sh \| bash` |
| bun（ccusage に使う） | `curl -fsSL https://bun.sh/install \| bash` |
| Miniconda | `/opt/miniconda3` に入れる（`common.zsh` がこの場所を読む） |
| Python・Ruby | `pyenv install 3.11`、`rbenv install 3.3.4` |
| App Store | Xcode、Microsoft To Do、PDFgear、SheetBridge |
| 配布元から | FL Studio、Studio One、Autodesk Fusion、FortiClient |

## 6. 前の Mac から移すもの

このリポジトリは公開しているので、次のものは入れていない。

| もの | 移し方 |
|---|---|
| トークンや API キー | 平文で写さず、発行し直す。シェルで使うものは `~/.config/zsh/local.zsh` に書く（`common.zsh` が読む。chezmoi には入れない） |
| `~/.zshrc` の個人用の行 | 要る行だけ `~/.config/zsh/local.zsh` に写す |
| `~/.gitconfig` | `git config --global user.name` と `user.email` を設定し、`git lfs install` を実行する |
| SSH の鍵 | 新しく作って GitHub などに登録する |
| kitty の保存済みセッション | `~/.config/kitty/sessions/` を写す。中のフォルダの場所が同じか確かめる |
| Claude Code の設定とスキル | `~/.claude` の `CLAUDE.md`、`settings.json`、`skills` を写す |
| 自作の道具 | `~/bin` を写す |
| SketchyBar の仕事用のアイコン | `~/.config/sketchybar/plugins/icon_map_private.sh` を写す |

## 一覧を新しくするとき

次で、いま Homebrew にあって Brewfile に無いものが分かる。`</dev/null` を付けると表示だけで終わる。外すと、削除してよいかを聞かれる。

```bash
brew bundle cleanup --file="$(chezmoi source-path)/Brewfile" </dev/null
```
