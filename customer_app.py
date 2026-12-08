import sqlite3
import tkinter as tk
from datetime import date, timedelta
from tkinter import messagebox, ttk

from hotel.booking import BookingError
from hotel.database import Database
from hotel.pricing import Pricing
from hotel.ui import table, yen


class CustomerApp:
    def __init__(self, root: tk.Tk, database: Database):
        self.root = root
        self.database = database
        self.rooms = {}
        today = date.today()
        self.check_in = tk.StringVar(value=today.isoformat())
        self.check_out = tk.StringVar(value=(today + timedelta(days=1)).isoformat())
        self.guest = tk.StringVar()
        self.quote = tk.StringVar(value="客室を選ぶと見積額が表示されます。")
        root.title("ホテル予約｜お客様")
        root.minsize(570, 440)
        body = ttk.Frame(root, padding=20)
        body.pack(fill="both", expand=True)
        ttk.Label(body, text="宿泊予約", font=("TkDefaultFont", 20, "bold")).pack(anchor="w")
        dates = ttk.Frame(body, padding=(0, 12))
        dates.pack(fill="x")
        for column, (label, variable) in enumerate(
            (("チェックイン", self.check_in), ("チェックアウト", self.check_out))
        ):
            ttk.Label(dates, text=label).grid(row=0, column=column, sticky="w")
            ttk.Entry(dates, textvariable=variable, width=16).grid(row=1, column=column,
                                                                  padx=(0, 10))
        ttk.Button(dates, text="空室を検索", command=self.search).grid(row=1, column=2)
        frame, self.tree = table(body, [("客室", 90), ("タイプ", 150), ("1泊料金", 155)])
        frame.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.update_quote)
        form = ttk.Frame(body, padding=(0, 12))
        form.pack(fill="x")
        ttk.Label(form, text="お名前").grid(row=0, column=0, sticky="w")
        ttk.Entry(form, textvariable=self.guest, width=25).grid(row=0, column=1,
                                                              padx=(10, 12))
        self.book_button = ttk.Button(form, text="予約する", command=self.reserve)
        self.book_button.grid(row=0, column=2)
        ttk.Label(body, textvariable=self.quote, wraplength=510).pack(anchor="w")
        for variable in (self.check_in, self.check_out):
            variable.trace_add("write", self.dates_changed)
        self.search()

    def dates_changed(self, *args):
        self.clear_results()
        self.quote.set("日付を変更しました。空室を検索してください。")

    def clear_results(self):
        self.tree.delete(*self.tree.get_children())
        self.rooms.clear()
        self.book_button.state(["disabled"])

    def search(self):
        self.clear_results()
        try:
            rooms = self.database.available_rooms(self.check_in.get(), self.check_out.get())
        except (BookingError, sqlite3.Error) as error:
            self.show_error(error)
            return
        for room in rooms:
            self.rooms[room.number] = room
            self.tree.insert("", "end", iid=room.number,
                             values=(room.number, room.kind, yen(room.nightly_rate)))
        self.quote.set(f"空室 {len(rooms)} 室。客室を選んでください。" if rooms else "空室がありません。")

    def selected_price(self):
        selection = self.tree.selection()
        if not selection:
            return None
        room = self.rooms[selection[0]]
        return Pricing.for_stay(self.check_in.get(), self.check_out.get(), room.nightly_rate)

    def update_quote(self, event=None):
        price = self.selected_price()
        if price is None:
            self.book_button.state(["disabled"])
            return
        self.book_button.state(["!disabled"])
        self.quote.set(f"見積額  {price.nights} 泊  {yen(price.total_yen)}")

    def reserve(self):
        price = self.selected_price()
        if price is None:
            return
        try:
            booking = self.database.create_booking(
                self.tree.selection()[0], self.guest.get(), self.check_in.get(),
                self.check_out.get(), expected_price=price,
            )
        except (BookingError, sqlite3.Error) as error:
            self.show_error(error)
            return
        messagebox.showinfo("予約完了", f"予約番号 {booking.id}\n"
                            f"確定金額 {yen(booking.total_yen)}", parent=self.root)
        self.guest.set("")
        self.search()

    def show_error(self, error):
        message = str(error) if isinstance(error, BookingError) else "データベースを確認してください。"
        messagebox.showerror("予約エラー", message, parent=self.root)


def main():
    database = Database()
    database.initialize()
    root = tk.Tk()
    CustomerApp(root, database)
    root.mainloop()


if __name__ == "__main__":
    main()
