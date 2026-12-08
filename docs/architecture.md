# アプリの構成

`customer_app.py` と `staff_app.py` は独立したプロセスです。同じ `hotel/database.py` の API と同じ SQLite ファイルを使います。スタッフが「最新の情報に更新」を押すと、別ウィンドウで作った予約を読めます。

| ファイル | 担当 |
| --- | --- |
| `hotel/room.py` | Room。客室番号、タイプ、現在の1泊料金 |
| `hotel/booking.py` | Booking。保存された予約。日付検証と画面に表示できる BookingError |
| `hotel/pricing.py` | Pricing。泊数、1泊料金、合計を一か所で計算 |
| `hotel/database.py` | Database。スキーマ、参照と更新、トランザクション |
| `hotel/ui.py` | 共通の料金・状態表記と一覧コンポーネント |
| `seed.py` | 初期データを挿入する CLI |

顧客画面で検索 → 客室を選択 → Pricing で見積り → Database が最新の空室・料金を再確認して保存 → DB の確定金額と予約番号を表示、の順です。スタッフ画面の操作も Database のメソッドを経由します。依存は UI → Database / Pricing → データクラスの向きです。
