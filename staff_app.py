import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from hotel.booking import BookingError
from hotel.database import Database
from hotel.ui import STATUS_LABELS, table, yen


class StaffApp:
    def __init__(self, root: tk.Tk, database: Database):
        self.root = root
        self.database = database
        self.bookings = {}
        self.detail = tk.StringVar()
        root.title("ホテル管理｜スタッフ")
        root.minsize(760, 490)
        body = ttk.Frame(root, padding=20)
        body.pack(fill="both", expand=True)
        ttk.Label(body, text="ホテル管理", font=("TkDefaultFont", 20, "bold")).pack(anchor="w")
        tabs = ttk.Notebook(body)
        tabs.pack(fill="both", expand=True, pady=(10, 0))
        bookings_page, rooms_page = ttk.Frame(tabs, padding=8), ttk.Frame(tabs, padding=8)
        tabs.add(bookings_page, text="予約一覧")
        tabs.add(rooms_page, text="客室一覧")
        frame, self.booking_table = table(
            bookings_page, [("番号", 55), ("お名前", 145), ("客室", 54), ("チェックイン", 105),
                            ("チェックアウト", 105), ("確定金額", 85), ("状態", 80)])
        frame.pack(fill="both", expand=True)
        self.booking_table.bind("<<TreeviewSelect>>", self.show_detail)
        ttk.Label(bookings_page, textvariable=self.detail, wraplength=660).pack(anchor="w", pady=8)
        actions = ttk.Frame(bookings_page)
        actions.pack(fill="x")
        ttk.Button(actions, text="最新の情報に更新", command=self.refresh).pack(side="left")
        self.pay_button = ttk.Button(actions, text="支払を登録",
                                     command=lambda: self.change_status(self.database.mark_paid))
        self.cancel_button = ttk.Button(actions, text="未払い予約を取消",
                                        command=lambda: self.change_status(self.database.cancel))
        for button in (self.pay_button, self.cancel_button):
            button.pack(side="right", padx=(8, 0))
        frame, self.room_table = table(rooms_page, [("客室", 125), ("タイプ", 180), ("1泊料金", 180)])
        frame.pack(fill="both", expand=True)
        self.show_detail()
        self.refresh()

    def refresh(self):
        try:
            rooms = self.database.rooms()
            bookings = self.database.bookings()
        except sqlite3.Error:
            messagebox.showerror("更新エラー", "データベースを確認してください。", parent=self.root)
            return
        selection = self.booking_table.selection()
        self.bookings = {str(booking.id): booking for booking in bookings}
        self.booking_table.delete(*self.booking_table.get_children())
        self.room_table.delete(*self.room_table.get_children())
        for room in rooms:
            self.room_table.insert("", "end", values=(room.number, room.kind, yen(room.nightly_rate)))
        for booking in bookings:
            self.booking_table.insert(
                "", "end", iid=str(booking.id),
                values=(booking.id, booking.guest_name, booking.room_number, booking.check_in,
                        booking.check_out, yen(booking.total_yen), STATUS_LABELS[booking.status]),
            )
        if selection and selection[0] in self.bookings:
            self.booking_table.selection_set(selection[0])
        self.show_detail()

    def selected_booking(self):
        selection = self.booking_table.selection()
        return self.bookings.get(selection[0]) if selection else None

    def show_detail(self, event=None):
        booking = self.selected_booking()
        if booking:
            self.detail.set(f"予約 {booking.id}  ｜  保存時の1泊料金 {yen(booking.nightly_rate)}"
                            f"  ｜  支払日 {booking.paid_on or '—'}")
        else:
            self.detail.set("予約を選ぶと詳細が表示されます。")
        state = "!disabled" if booking and booking.status == "unpaid" else "disabled"
        for button in (self.pay_button, self.cancel_button):
            button.state([state])

    def change_status(self, action):
        booking = self.selected_booking()
        if not booking:
            return
        if not messagebox.askyesno("確認", f"予約 {booking.id} の状態を変更しますか？",
                                   parent=self.root):
            return
        try:
            action(booking.id)
        except (BookingError, sqlite3.Error) as error:
            message = str(error) if isinstance(error, BookingError) else "データベースを確認してください。"
            messagebox.showerror("変更エラー", message, parent=self.root)
        self.refresh()


def main():
    database = Database()
    database.initialize()
    root = tk.Tk()
    StaffApp(root, database)
    root.mainloop()


if __name__ == "__main__":
    main()
