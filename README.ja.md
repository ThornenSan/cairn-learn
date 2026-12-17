# Cairn Learn（日本語）

[English](README.md)

Cairn Learn は、AI エージェント（Claude Code）が先生になって、どんな科目でも一緒に学べる学習システムです。プログラミングを学び始めたばかりの人でも使えます。

- **短いセッションで学ぶ**: 1 回 20〜45 分。説明を読むだけでなく、AI が質問し、あなたが自分の言葉で答えます。
- **忘れる前に復習**: 答えの結果から、次に復習する日を自動で決めます（FSRS という仕組み）。
- **進み具合が見える**: ブラウザで開くダッシュボードに、ロードマップ・学習カレンダー・苦手なところが表示されます。日本語と英語を切り替えられます。
- **ノートは自分のもの**: 学んだ内容はすべて、あなたのパソコンの普通の Markdown ファイルに保存されます。

教える言語は最初に選べます。日本語を選ぶと、説明・質問・ノートは日本語になり、専門用語は最初に出てきたときに英語も併記します（例: クロージャ (closure)）。英語の資料のほうが良い場合は、英語の資料に日本語の要約を付けて紹介します。

> **動作確認済みの環境**: macOS。Linux はおそらく動きます。Windows は未確認です（使う場合は WSL を推奨）。

## 1. 準備するもの

上から順番にインストールしてください。

- [ ] **Claude の有料プラン**（Pro 以上）または Anthropic API のアカウント。Claude Code を使うのに必要です。
- [ ] **Claude Code**: ターミナルを開いて、次の 1 行を貼り付けて Enter を押します（ダウンロード中は何も表示されないので、終わるまで待ちます）。
  ```sh
  curl -fsSL https://claude.ai/install.sh | bash
  ```
  終わったら新しいターミナルを開いて `claude --version` を実行し、バージョンが表示されれば OK です。ターミナルが初めての人は [Terminal guide for new users](https://code.claude.com/docs/en/terminal-guide)（英語）も参考にしてください。
- [ ] **uv**: Cairn の進捗を保存する部品（MCP サーバー）を動かすのに使います。Python は uv が自動で用意するので、別にインストールする必要はありません。
  ```sh
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```
  新しいターミナルで `uv --version` が表示されれば OK です。詳しくは [uv のドキュメント](https://docs.astral.sh/uv/)（英語）へ。
- [ ] **Git**: macOS では、ターミナルで `git --version` を実行すると、未インストールの場合はインストール画面が出ます。
- [ ] **VS Code**（おすすめ）: [code.visualstudio.com](https://code.visualstudio.com/) から。コードの練習問題を書く場所で、ダッシュボードの「ノートを開く」もここで開きます。
- [ ] **Node.js**（JavaScript を学ぶ場合だけ）: [nodejs.org](https://nodejs.org/) から LTS 版を入れます。ほかの言語を学ぶ場合は、最初のセッションで AI が必要なものを案内します。

## 2. Cairn をインストールする

Cairn は学習用フォルダ `~/CairnLearn` の中だけにインストールします。こうすると、ほかの作業で Claude Code を使うときには Cairn が読み込まれず、邪魔になりません。このフォルダの中では、Claude があなたのコーチとして話します（出力スタイル「Cairn coach」）。

ターミナルで次を 1 行ずつ実行します。

```sh
mkdir -p ~/CairnLearn && cd ~/CairnLearn
claude plugin marketplace add <owner>/cairn-learn
claude plugin install cairn@cairn-learn --scope project
```

### 自動アップデートをオンにする

Claude Code は、公式以外のプラグインの自動アップデートを最初はオフにしています。オンにしておくと、新しいバージョンが出たときに自動で更新されます。

1. `~/CairnLearn` で `claude` を起動します。
2. `/plugin` と入力して Enter。
3. **Marketplaces** を開き、`cairn-learn` を選んで、自動アップデート（auto-update）をオンにします。

更新されると `Plugin updated: cairn · Run /reload-plugins to apply` と表示されます。そのときは `/reload-plugins` と入力してください。

## 3. 最初のセッション

1. ターミナルで学習用フォルダに移動して、Claude Code を起動します。
   ```sh
   cd ~/CairnLearn
   claude
   ```
2. 「**JavaScriptを学びたい**」と入力します（ほかの科目でもかまいません）。
3. 最初に、教える言語を聞かれます。「日本語」と答えてください。
4. 続けて、目標・学習時間・今の知識について質問され、簡単なクイズで今のレベルを確認します。楽器の演奏や会話のように Cairn が見たり聞いたりできないスキルや、医療・法律のように本物の先生が必要な分野があれば、そのことも最初に伝えます。最後にロードマップ（学ぶ順番）が提案されるので、よければ承認します。

次からは、学習用フォルダで `claude` を起動して、こう言うだけです。

| 言うこと | 何が起きるか |
|---|---|
| 「今日は何をすればいい？」 | 復習・新しい内容・プロジェクトから、今やるべきことを 1 つ提案します |
| 「勉強しよう」 | 同じく、今日のおすすめから始めます |
| 「JavaScriptを学ぼう」 | 新しい概念を 1 つ学ぶセッション |
| 「復習したい」 | 新しい内容なしで、復習だけ |

セッションごとに新しい Claude Code を起動するのがおすすめです。前回の続きはファイルに保存されているので、話がつながります。

## 4. ちゃんと動いているか確認する

- **Claude Code の中で `/mcp` と入力**: 一覧に `cairn` があり、connected（接続済み）になっていれば OK です。
- **ダッシュボードを開く**: `~/CairnLearn/vault/dashboard.html` をブラウザで開きます（セッションで進捗があると自動で開きます）。右上のボタンで「English / 日本語」を切り替えられます。最初は、assess で選んだ言語で表示されます。

## 5. 困ったとき

| 症状 | 対処 |
|---|---|
| `claude: command not found` と出る | インストール後に新しいターミナルを開いてください。 |
| `/mcp` に `cairn` がない、または接続できない | `uv --version` で uv が入っているか確認し、Claude Code を一度終了して `~/CairnLearn` で起動し直してください。 |
| 入力欄に答えの候補（グレーの文字）が出る | `~/CairnLearn` で起動すると自動でオフになります。ほかのフォルダで使う場合は `/config` の **Prompt suggestions** をオフにしてください。 |
| 「Plugin updated」と表示された | `/reload-plugins` と入力してください。 |
| ダッシュボードが英語になっている | 右上の「日本語」ボタンを押してください。選んだ言語はブラウザが覚えます。 |
| VS Code の内蔵ブラウザで「ノートを開く」や演習のリンクが開かない | 内蔵ブラウザはエディタを開くリンクに対応していません。横の「パスをコピー」を押し、VS Code で Cmd+P（Windows は Ctrl+P）を押して貼り付けると開けます。Chrome や Safari で開けばリンクがそのまま使えます。 |
| AI が英語で話す | 「日本語で教えて」と伝えてください。ずっと日本語にしたい場合は「教える言語を日本語にして」と伝えると、`~/CairnLearn/vault/_learner.md` の `## Language` が更新されます。 |

## 6. データとプライバシー

- 学習データはすべて `~/CairnLearn` にあります（ノートは `vault/`、コードの練習問題は `code/`、自分用の設定は `config.yaml`）。Cairn をアップデートしても、このフォルダには触れません。
- セッション中の会話は、ほかの Claude Code の利用と同じく Claude（Anthropic）で処理されます。
- **バックアップ（任意）**: `~/CairnLearn` で `git init` を実行すると、セッションの終わりに毎回コミットされます。GitHub などにバックアップする場合は、必ず **非公開（private）** のリポジトリを使ってください。
- このリポジトリを fork して学習データを保存しないでください。公開リポジトリの fork は公開されます。

詳しい設定やほかのエージェント（Codex など）での使い方は、[英語の README](README.md) を見てください。
