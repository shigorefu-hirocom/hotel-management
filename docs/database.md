# SQLite

両アプリの既定パスはリポジトリ内の `data/hotel.db`。テストは `Database(path)` に一時 DB を渡します。実行時データは Git の対象外です。

| テーブル | 列 |
| --- | --- |
| rooms | number (TEXT 主キー), kind (TEXT), nightly_rate (INTEGER) |
| bookings | id (INTEGER 主キー), room_number (rooms.number への外部キー), guest_name, check_in, check_out, nightly_rate, total_yen, status, paid_on |

日付は ISO 形式の TEXT。予約時の nightly_rate と total_yen は整数。status は unpaid / paid / cancelled。paid_on は paid のときだけ値を持ちます。既存予約と空室の競合は、同室かつ取消済み以外で `既存.check_in < 新規.check_out AND 既存.check_out > 新規.check_in` のとき発生します。

DB の接続ごとに外部キーを有効化します。空室の再確認と INSERT、支払、取消は `BEGIN IMMEDIATE` を使います。成功時にコミットし、例外でロールバックします。SQL に値を入れるときは `?` とタプルを使います。

スキーマは `PRAGMA user_version = 1`。初期化は繰り返し実行できます。変更時は古い DB と新規 DB の両方をテストし、バージョンを進める移行処理で既存の金額と状態を維持します。

新しい DB に `python seed.py` を実行すると、2026年9～11月に客室10室、予約40件（支払済み28、未払い8、取消済み4）が入ります。再実行で追加されません。
