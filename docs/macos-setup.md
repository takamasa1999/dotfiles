# macOS の設定（AeroSpace・SketchyBar・Alfred）

このリポジトリを `chezmoi apply` で反映した後に、手で変える設定をまとめる。ねらいは次の3つ。

- macOS の既定のショートカットとジェスチャーを残す。
- AeroSpace はウィンドウの管理だけに使う。
- AI の画面操作（Claude の computer use、Claude in Chrome）とぶつけない。

2026-12-23 に macOS 27.2.1、AeroSpace 0.22.2-Beta、SketchyBar 2.24.1、Alfred 5.8.2 で確かめた。2026-12-25 に AeroSpace を 0.23.0-Beta に上げ、ネイティブのタブの設定を足し、キーを ⌥ から ⌃⌥ に移した。

## キーの分担

| 持ち主 | キー |
|---|---|
| macOS（触らない） | ⌘Space（Spotlight）、⌃Space・⌃⌥Space（入力ソース）、⌘⇧3・⌘⇧4・⌘⇧5（スクリーンショット）、⌃⌘Space（絵文字） |
| AeroSpace | ⌃⌥1〜0・⌃⌥⇧1〜0（ワークスペース）、⌃⌥h/j/k/l・⌃⌥⇧h/j/k/l（フォーカス・移動）、⌃⌥/・⌃⌥,（レイアウト）、⌃⌥-・⌃⌥=（大きさ）、⌃⌥f（AeroSpace の fullscreen）、⌃⌥Tab・⌃⌥⇧Tab（直前のワークスペース・隣のモニター）、⌃⌥⇧;（service モード） |
| Alfred | ⌘⌥Space（検索）、⌘⌥V（クリップボードの履歴） |

- AeroSpace のキーを ⌃⌥ にしたのは、Secure Input の間（パスワード欄にいるときや、パスワード管理のアプリが入れたとき）も効くようにするため。macOS は Secure Input の間、⌃ も ⌘ も含まないショートカット（⌥ だけ、⌥⇧）を止める。2026-12-25 に、kitty の Secure Keyboard Entry をオンにした状態で ⌥ のキーが止まり、⌃⌥ のキーが効くことを確かめた。
- ⌃ だけにしなかったのは、アプリの ⌃ のキー（nvim のペインの移動に使う ⌃h/j/k/l、vim の ⌃f、シェルの ⌃k・⌃l、ブラウザの ⌃Tab）を AeroSpace が取ってしまうため。
- macOS の既定で ⌃⌥ を使うのは ⌃⌥Space（入力ソースの切り替え）だけで、割り当てていない。
- Alfred のキーは、同じ理由で ⌥ から ⌘⌥ に移した（2026-12-25）。Secure Input の間に効くかは、まだ確かめていない。
- ⌘⌥Space は macOS の「Finder の検索ウィンドウを表示」の既定のキーなので、そちらを切る（下の System Settings）。
- Finder の ⌘⌥V（コピーした項目をここに移動）は、Alfred が先に取る。
- service モードでは、r で並びを平らに戻し、t で選んだウィンドウを浮かせる（もう一度押すとタイルに戻る）。1回押すか Esc で抜ける。モードの間は SketchyBar に「SERVICE」が出る。
- スクリーンショットは macOS の既定に任せ、AeroSpace には割り当てない。

## ネイティブのタブ

macOS は、Finder や Terminal のタブ1枚ずつをウィンドウとして WM に知らせる。AeroSpace の `experimental-native-tabs = true` で、タブのまとまりを1つのウィンドウとして並べる（0.22.0-Beta からの試験的な機能。変えたら AeroSpace の再起動が要る）。2026-12-25 に、Finder の2枚のタブが1つのウィンドウとして並ぶことを確かめた。

- 既知の不具合：浮かせたウィンドウでタブを替えるとフォーカスが飛ぶ（[#2428](https://github.com/nikitabobko/AeroSpace/issues/2428)）、`subscribe` がタブの切り替えを新しいウィンドウとして知らせる（[#2429](https://github.com/nikitabobko/AeroSpace/issues/2429)）、`close` がタブだけを閉じる（[#2431](https://github.com/nikitabobko/AeroSpace/issues/2431)）。SketchyBar は `subscribe` を使っていないので、#2429 の影響は受けない。
- この設定にすると、`--window-id` に渡す番号は AeroSpace 自身の番号になる（macOS のウィンドウ番号ではない）。

## ジェスチャー

AeroSpace は macOS の Space を1つだけ使い、隠れたワークスペースのウィンドウを画面の隅へ寄せる。そのため、Space を前提にした操作だけが使えなくなる。

| 操作 | AeroSpace と並べたとき |
|---|---|
| 上へスワイプ（Mission Control）、下へスワイプ（App Exposé） | 使える。選ぶと、そのウィンドウのワークスペースへ移る |
| ⌘Tab、Dock のクリック | 使える。そのアプリのワークスペースへ移る |
| 左右へスワイプ | 何も起きない（Space が1つのため） |
| ネイティブのフルスクリーン | 使わない。代わりに ⌃⌥f |

## System Settings

| 場所 | 値 | 理由 |
|---|---|---|
| Desktop & Dock → Stage Manager | オフ | AeroSpace と同時に使えない |
| Desktop & Dock → Displays have separate Spaces | オフ（再ログインで効く） | AeroSpace の推奨（[ガイドの注意](https://nikitabobko.github.io/AeroSpace/guide#a-note-on-displays-have-separate-spaces)） |
| Desktop & Dock → Click wallpaper to reveal desktop | Only in Stage Manager | タイルのすき間を押すと、全部のウィンドウが脇へ動く |
| Desktop & Dock → Drag windows to screen edges to tile、Drag windows to menu bar to fill screen、Hold ⌥ key while dragging windows to tile | 3つともオフ | macOS のタイルが AeroSpace と取り合う |
| Desktop & Dock → Automatically hide and show the Dock | オン | 並べる広さが増え、隅に寄せたウィンドウも目立たない |
| Desktop & Dock → Group windows by application | オン | Mission Control で、隅に寄せたウィンドウが小さく固まるのを和らげる（[ガイドの注意](https://nikitabobko.github.io/AeroSpace/guide#a-note-on-mission-control)） |
| Menu Bar → Automatically hide and show the menu bar | Always | SketchyBar をメニューバーの場所に重ねる |
| Displays → Arrange | どのモニターも、右下か左下の角をほかのモニターに接しないようにする | AeroSpace が隠すウィンドウをその角に寄せる |
| Keyboard → Keyboard Shortcuts → Spotlight → Show Finder search window | オフ | Alfred の ⌘⌥Space とぶつかる |
| Privacy & Security → Accessibility | AeroSpace と Alfred 5 を許可する | 動くのに要る |

macOS 27.3 に上げたら、AeroSpace を System & App Protection Override にも入れる（[#2403](https://github.com/nikitabobko/AeroSpace/discussions/2403)）。

kitty のメニューの Secure Keyboard Entry は、オンでも AeroSpace の ⌃⌥ のキーが効く。

設定が入ったかは、次の値で確かめられる。

```bash
defaults read com.apple.WindowManager GloballyEnabled                   # 0：Stage Manager がオフ
defaults read com.apple.WindowManager EnableStandardClickToShowDesktop  # 0：Only in Stage Manager
defaults read com.apple.WindowManager EnableTilingByEdgeDrag            # 0
defaults read com.apple.WindowManager EnableTopTilingByEdgeDrag         # 0
defaults read com.apple.WindowManager EnableTilingOptionAccelerator     # 0
defaults read com.apple.dock autohide                                   # 1：Dock を自動で隠す
defaults read com.apple.dock expose-group-apps                          # 1：Group windows by application
defaults read com.apple.spaces spans-displays                           # 1：Displays have separate Spaces がオフ
defaults read NSGlobalDomain _HIHideMenuBar                             # 1：メニューバーを自動で隠す
```

## Alfred

Alfred 5 を使う（`brew install --cask alfred@5`）。リポジトリには次の設定が入っている。

- キー：⌘⌥Space で検索、⌘⌥V でクリップボードの履歴。
- テーマ「macOS Wide」：窓の幅を 900 にして、クリップボードの画像のプレビューを大きくした。
- ワークフローは gd だけ。通貨・単位の換算は Spotlight に任せ、絵文字は macOS の ⌃⌘Space に任せる。

Alfred の設定画面で、手で次を行う。

1. Advanced の Set preferences folder で `~/.config/alfred` を選ぶ（[README](../README.md) の画像）。
2. Features → Default Results の Search Scope に `~/Library/CloudStorage` が無ければ、Reset... → Reset to Applications and Home で入れ直す。Google ドライブのファイルが検索に出るようになる。
3. 使わない機能を切る：Calculator、Dictionary、Contacts、System のコマンド、Default Results の Fallbacks（Web 検索の候補）。System のコマンドは、Enter の押し間違いで再起動やログアウトが動くので切る。
4. Features → Clipboard History の Ignore Apps に、パスワードを扱うアプリ（Bitwarden、Ente Auth、Passwords、Keychain Access）を足す。
5. Alfred が許可を求めたら、Accessibility を許可する（クリップボードの履歴から貼り付けるのに要る）。

### gd（Google ドライブの検索）

`gd 名前` で、Google ドライブ全体（共有ドライブと共有アイテムを含む）をファイル名で探す。Enter で Finder に出し（手元に同期していないものはブラウザ）、⌘Enter でブラウザ、⌥Enter でリンクをコピーする。

最初に一度、Google にサインインする。Google Cloud の OAuth クライアント（Desktop app）の JSON を `~/.config/google-drive-mcp/gcp-oauth.keys.json` に置くか、引数で渡して、次を実行する。ブラウザで許可すると、トークンがキーチェーン（`alfred-gd`）に入る。読むのはファイル名などの情報だけ（`drive.metadata.readonly`）で、秘密はリポジトリにもディスクにも書かない。

```bash
~/.config/alfred/Alfred.alfredpreferences/workflows/user.workflow.F74A31E0-0D86-4739-81EB-041C219E8E9B/gd_auth.py
```

## AI に画面を操作させるとき

AeroSpace を動かしたままでよい。気をつけるのは、AI に AeroSpace の ⌃⌥ のキー（⌃⌥数字、⌃⌥h〜l など）を押させないことだけ。

```mermaid
flowchart LR
  cic["Claude in Chrome"] -->|ページを直接扱う| ok1["隠れたワークスペースの Chrome でも動く"]
  cu["computer use"] -->|アプリを前に出す| ok2["AeroSpace がそのワークスペースへ移って見せる"]
  key["AI が送る ⌃⌥ のキー"] -->|AeroSpace が先に取る| ng["押させない"]
```

2026-12-23 に試した結果は次のとおり。

| 試したこと | 結果 |
|---|---|
| アプリを前に出す（`open -a` で代わりに試した） | AeroSpace がそのアプリのワークスペースへ移った。カーソルは動かなかった |
| System Events で ⌥2 を送る | AeroSpace のキーとして受け取られ、ワークスペース 2 へ移った |
| 隠れたワークスペースの Chrome を Claude in Chrome で操作する | タブを開く・撮る・ページを読む、どれも動いた。ワークスペースもフォーカスも変わらなかった |
| 隠れたワークスペースのウィンドウを、ウィンドウ単位で撮る（`screencapture -l`） | 全体が写った |

設定では、次の2つを守る。

- focus-follows-mouse は入れない。AI がカーソルを動かすたびにフォーカスが移るため。
- ワークスペースやモニターが変わったときのカーソルの中央寄せは `monitor-lazy-center` にする。カーソルがフォーカスのあるモニターにあれば動かないので、内蔵ディスプレイだけのときは動かない。⌃⌥数字で移ったときだけ、必ず中央へ寄せる。

どうしても止めたいときは、`aerospace enable off` で止め、`aerospace enable on` で戻す。AeroSpace は止めている間も並びを覚えていて、戻すと同じワークスペースと並びに戻る。止めている間は、SketchyBar に「AEROSPACE OFF」が出る。

まだ確かめていないのは、次の3つ。

- computer use の背景のクリックが、隅に寄せたウィンドウに効くか。
- 外部モニターをつないだときの中央寄せ。
- 止めている間に AI が閉じたアプリを、戻したときにどう扱うか。
