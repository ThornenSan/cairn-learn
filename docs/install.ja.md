# Cairn Learn のインストール

[English](install.md) · [README に戻る](../README.ja.md)

Cairn は 2 つの部分でできています。

- **システム:** 教えるためのスキルと、進捗を保存する MCP サーバー。Claude Code のプラグインとして、またはこのリポジトリの clone として入れます。
- **学習用フォルダ:** `~/CairnLearn`。ノートと練習問題がここに保存されます。システムをアップデートしても、このフォルダには触れません。別の場所にしたい場合は、環境変数 `CAIRN_HOME` にそのフォルダを指定します。

## エージェントに任せる

AI エージェントをすでに使っているなら、このガイドの手順をエージェントが代わりに進めてくれます。どのフォルダで開いてもかまいません。次の文を貼り付けてください。

```text
Cairn Learn をセットアップしてください。
https://raw.githubusercontent.com/ThornenSan/cairn-learn/main/docs/install.ja.md
のインストールガイドを読み、あなた（このエージェント）向けの手順に従ってください。
コマンドを実行する前に、何をするのかを説明してください。
最後に、私が自分でやる必要のある手順を教えてください。
```

あなたが行うこと:

- **エージェント自体のインストール。** この方法は、すでに使っているエージェントから行います。
- エージェントが実行したいコマンドや、uv がない場合のインストールに **許可を出す**こと。
- **Claude Code:** `~/CairnLearn` で `claude` を起動し、「このフォルダのファイルを信頼しますか？」に **Yes** と答えること。自動アップデートを使う場合は、`/plugin` メニューでオンにすること（[手順 4](#claude-code)）。
- **Codex:** clone したフォルダで `--add-dir ~/CairnLearn` を付けて Codex を起動すること（[手順 2](#codex)）。

自分で設定する場合は、使うエージェントを選んでください。

- [Claude Code](#claude-code)（おすすめ: プラグインがすべて設定します）
- [Codex](#codex)
- [ほかのエージェント](#ほかのエージェント)

## 必要なもの

- [ ] **AI エージェントと、そのアカウント。** たとえば Claude Code なら Claude の有料プラン（Pro 以上）か Anthropic API のアカウント、Codex なら ChatGPT のプランです。
- [ ] **uv**: Cairn の MCP サーバーを動かします。Python など、サーバーに必要なものは uv が用意します。ターミナルに貼り付けて実行します。
  ```sh
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```
  新しいターミナルを開いて `uv --version` を実行し、バージョンが表示されれば OK です。詳しくは [uv のドキュメント](https://docs.astral.sh/uv/)（英語）へ。
- [ ] **Git**: macOS では、`git --version` を実行すると、未インストールの場合はインストール画面が出ます。
- [ ] **コードエディタ**（プログラミングを学ぶ場合）: どのエディタでもかまいません。おすすめは [VS Code](https://code.visualstudio.com/) です。
- [ ] **学ぶ言語の道具**（プログラミングを学ぶ場合）: JavaScript なら [Node.js](https://nodejs.org/) の LTS 版を入れます。ほかの言語は、最初のセッションでコーチが必要なものを案内します。

macOS で確認済みです。Linux でもおそらく動きます。Windows は未確認なので、使う場合は WSL がおすすめです。

## Claude Code

1. **Claude Code をインストールする。** ターミナルに貼り付けて Enter を押します。ダウンロード中は何も表示されないので、終わるまで待ちます。
   ```sh
   curl -fsSL https://claude.ai/install.sh | bash
   ```
   新しいターミナルを開いて `claude --version` を実行します。ターミナルが初めての人は、Anthropic の [Terminal guide for new users](https://code.claude.com/docs/en/terminal-guide)（英語）も参考にしてください。

2. **学習用フォルダに Cairn をインストールする。** ここに入れておくと、Cairn は勉強するときだけ読み込まれ、ほかの作業で Claude Code を使うときの邪魔になりません。
   ```sh
   mkdir -p ~/CairnLearn && cd ~/CairnLearn
   claude plugin marketplace add ThornenSan/cairn-learn
   claude plugin install cairn@cairn-learn --scope project
   ```
   プラグインに入っているもの:

   - スキル（`/cairn:learn` など）
   - 進捗を保存する MCP サーバー `cairn`
   - 出力スタイル `Cairn coach`（Claude がコーチとして話します）

   すべての Claude Code セッションで Cairn を使いたい場合は、2 つの `claude plugin` コマンドをどのフォルダで実行してもかまいません。そのときは `--scope project` を付けません。セッションごとに約 900 トークン増えます。

3. **起動して、フォルダを信頼する。**
   ```sh
   cd ~/CairnLearn
   claude
   ```
   初めて起動すると「このフォルダのファイルを信頼しますか？（Do you trust the files in this folder?）」と聞かれます。**Yes** を選んでください。
   - これでフォルダの設定が有効になり、授業中に毎回「許可しますか？」と聞かれなくなります。対象は、Cairn のツール、`vault/` と `code/` の中の編集、プラグインのスキルファイルの読み込み、練習問題のテストの実行です。
   - それ以外の操作（パッケージのインストールなど）は今まで通り確認されます。
   - 同じ設定で、Claude Code の入力候補（次に打つ内容を予想するグレーの文字。クイズの答えが見えてしまうことがあります）もオフになります。

4. **自動アップデートをオンにする。** Claude Code は、公式以外のプラグインの自動アップデートを最初はオフにしています。
   1. Claude Code で `/plugin` と入力します。
   2. **Marketplaces** を開き、`cairn-learn` を選びます。
   3. 自動アップデート（auto-update）をオンにします。

   `Plugin updated: cairn · Run /reload-plugins to apply` と表示されたら、`/reload-plugins` と入力してください。手動で更新する場合は、`~/CairnLearn` で次を実行します。
   ```sh
   claude plugin marketplace update cairn-learn
   claude plugin update cairn@cairn-learn --scope project
   ```

5. **動作を確認する。** Claude Code で `/mcp` と入力し、`cairn` が connected（接続済み）になっていれば OK です。「〇〇を学びたい」と話しかけて、最初の科目を始めましょう。

## Codex

Codex は、このリポジトリの clone から Cairn の指示（`AGENTS.md`）とスキルを読み込みます。2026-12-17 に Codex CLI 0.174 で、科目の開始、「今日は何をすればいい？」、学習セッションが動くことを確認しました。

1. **clone して準備する。** この手順には Python 3.11 以上が必要です。
   ```sh
   git clone https://github.com/ThornenSan/cairn-learn.git ~/cairn-learn   # fork ではなく clone
   cd ~/cairn-learn
   scripts/init.sh
   ```
   `init.sh` がすること:

   - `~/CairnLearn` を作る
   - スクリプトに必要なものを `.venv` に入れる
   - Codex がスキルを探す場所（`.agents/skills`）にリンクを作る

2. **Codex を clone の中で起動する**（学習用フォルダではありません）。
   ```sh
   cd ~/cairn-learn
   codex --add-dir ~/CairnLearn
   ```
   `--add-dir` を付けると、clone の外にある `~/CairnLearn` に Codex がノートを書けるようになります。

3. **任意: MCP サーバー。** なくても、スキルは `scripts/cairn.py` で保存するので問題なく動きます。追加する場合（Codex では未確認）:
   ```sh
   codex mcp add cairn -- uv run --quiet ~/cairn-learn/scripts/mcp_server.py
   ```

4. **アップデート**は `~/cairn-learn` で `git pull` です。

## ほかのエージェント

[Agent Skills](https://agentskills.io) に対応し、`AGENTS.md` を読むエージェントなら、Cairn を使えるはずです。まだ確認していないので、試した方は、どうなったかを issue で教えてもらえるとうれしいです。

1. [Codex](#codex) の手順 1 と同じように、clone して `scripts/init.sh` を実行します。
2. エージェントに指示とスキルの場所を教えます。
   - 指示: clone の中の `AGENTS.md`。ほとんどのエージェントは自動で読みます。
   - スキル: エージェントが読むフォルダから `skills/` にリンクを張ります。例: `ln -s ../skills .youragent/skills`。Claude Code と Codex の場合のやり方は `scripts/link_skills.sh` にあります。
3. 任意: エージェントの MCP 設定にサーバーを追加します。コマンドは `uv`、引数は `run --quiet /path/to/cairn-learn/scripts/mcp_server.py` です。なくても、スキルは `scripts/cairn.py` を使います。
4. エージェントを clone の中で起動し、`~/CairnLearn` に書き込めるようにします。

Claude Code もこの方法で、プラグインなしで使えます。clone の中で `claude` を起動すると、`AGENTS.md` と `.claude/skills` を読み込みます。ただし、出力スタイル `Cairn coach` と MCP サーバーは、自分で追加しない限り使えません。

## 確認済みのエージェント

| エージェント | 方法 | 状態 |
| --- | --- | --- |
| Claude Code | プラグイン | 動作確認済み: 科目の開始と学習セッション。新しいコピーで確認（2026-12-17） |
| Claude Code | clone | 動作確認済み: 開発中ずっと使用 |
| Codex CLI | clone | 動作確認済み: 科目の開始、今日のおすすめ、学習セッション。サンドボックスはオンのまま（2026-12-17）。MCP サーバーは未確認 |
| Agent Skills 対応のほかのエージェント | clone | 未確認 |

## 古い clone からの移行

以前のバージョンで、ノートをリポジトリの中の `vault/` に置いていましたか？ clone の中で `.venv/bin/python scripts/cairn.py migrate` を一度実行すると、`~/CairnLearn` にコピーされます。
