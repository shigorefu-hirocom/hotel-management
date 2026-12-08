# ホテル管理｜Agent Skills 実習のスターター

顧客用の宿泊予約アプリとスタッフ用の管理アプリを、別々の Tkinter ウィンドウで使います。両方が同じ SQLite を参照します。

## 準備（macOS / VS Code）

Python 3.11 以降と Tk が必要です。Python.org 版の Python を利用できます。VS Code でこのフォルダを開き、ターミナルで次を実行します。

```sh
python3 --version
python3 -m tkinter
```

Tk の確認ウィンドウを閉じてから続けます。`_tkinter` のエラーが出る場合は Tk 同梱の Python を選び、VS Code の `Python: Select Interpreter` でも同じ環境を指定します。

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python seed.py
python -m pytest
```

別々の VS Code ターミナルで起動します。

```sh
.venv/bin/python customer_app.py
```

```sh
.venv/bin/python staff_app.py
```

## 動作を確認

1. 顧客画面で日付を入力し「空室を検索」。客室を選び、`¥6,000` のシングルなら2泊の見積額が `¥12,000` になることを確認します。
2. 架空の名前で予約し、予約番号と確定金額を確認します。同室・同期間は検索結果から外れます。
3. スタッフ画面で「最新の情報に更新」を押し、予約を選んで詳細を読みます。支払登録すると支払日が表示され、取消は無効になります。
4. 別の未払い予約を取り消し、同じ期間を顧客画面で再検索します。取消済みの予約はスタッフ画面の履歴に残ります。客室一覧には10室が表示されます。

初期データは架空の予約40件です。`python seed.py` は既存のデータを維持します。別ファイルへの試験用データ作成は `python seed.py --db data/test-hotel.db`。両アプリの既定 DB は `data/hotel.db` です。

## 仕様を読む

[構成](docs/architecture.md) · [SQLite](docs/database.md) · [UI ガイド](docs/ui-style-guide.md) · [業務ルール](docs/business-rules.md)
