# ホテル管理｜Agent Skills 実習のスターター

顧客用の宿泊予約アプリとスタッフ用の管理アプリを、別々の Tkinter ウィンドウで使います。両方が同じ SQLite を参照します。

## 準備（Windows / VS Code）

[Windows 版 Python](https://www.python.org/downloads/windows/)（3.11 以降）、[Git for Windows](https://git-scm.com/install/windows)、VS Code を用意します。インストール後はターミナルを開き直してください。

PowerShell でリポジトリを取得します。

```powershell
git clone https://github.com/shigorefu-hirocom/hotel-management.git
cd hotel-management
```

VS Code の「ファイル」→「フォルダーを開く」で `hotel-management` を開き、「ターミナル」→「新しいターミナル」で PowerShell を開きます。Python と Tkinter を確認します。

```powershell
py --version
py -m tkinter
```

Tk の確認ウィンドウを閉じてから続けます。`py` が使えず `python` が使える場合は、`py` の代わりに `python` を使います。Tk のウィンドウが開かない場合は、Tkinter を使える Windows 版 Python のインストールを確認してください。

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe seed.py
.\.venv\Scripts\python.exe -m pytest -q
```

初回は客室10室と架空の予約40件が登録され、テストは11件通ります。VS Code の `Python: Select Interpreter` で `.venv\Scripts\python.exe` を選べます。上のコマンドは PowerShell で仮想環境を有効化する手順なしで実行できます。

## 起動する

同じ `hotel-management` フォルダーを開いた二つの PowerShell ターミナルで、それぞれ次を実行します。両方のウィンドウを開いたまま動作確認できます。

顧客用

```powershell
.\.venv\Scripts\python.exe customer_app.py
```

スタッフ用

```powershell
.\.venv\Scripts\python.exe staff_app.py
```

## 動作を確認

1. 顧客画面で日付を入力し「空室を検索」。客室を選び、`¥6,000` のシングルなら2泊の見積額が `¥12,000` になることを確認します。
2. 架空の名前で予約し、予約番号と確定金額を確認します。同室・同期間は検索結果から外れます。
3. スタッフ画面で「最新の情報に更新」を押し、予約を選んで詳細を読みます。支払登録すると支払日が表示され、取消は無効になります。
4. 別の未払い予約を取り消し、同じ期間を顧客画面で再検索します。取消済みの予約はスタッフ画面の履歴に残ります。客室一覧には10室が表示されます。

初期データは架空の予約40件です。`.\.venv\Scripts\python.exe seed.py` は既存のデータを維持します。別ファイルへの試験用データ作成は `.\.venv\Scripts\python.exe seed.py --db data\test-hotel.db`。両アプリの既定 DB は `data/hotel.db` です。

## 仕様を読む

[構成](docs/architecture.md) · [SQLite](docs/database.md) · [UI ガイド](docs/ui-style-guide.md) · [業務ルール](docs/business-rules.md)
