# ホテル管理の実習

対象は Python 初学者です。変更を小さく分け、既存コードと日本語 UI の表現を確認してから編集してください。

- 画面・処理の分担は [architecture](docs/architecture.md)、画面の表現は [UI](docs/ui-style-guide.md)、予約の条件と金額は [business rules](docs/business-rules.md)、テーブルと移行は [database](docs/database.md) を確認します。
- 画面は入力と表示を担当します。予約、料金、DB 更新の条件は共有モジュールに置きます。円は整数、SQL の値はプレースホルダーを使います。
- 既存データを保つ移行にしてください。実習では架空データのみを扱い、アカウント情報を出力しません。
- 依頼された範囲で変更します。外部サービス、公開、Git push は指示がある場合に限ります。
- 変更後に `python -m pytest` を実行し、UI 変更時は確認した操作を報告します。
