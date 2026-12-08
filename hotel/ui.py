from tkinter import ttk

STATUS_LABELS = {"unpaid": "未払い", "paid": "支払済み", "cancelled": "取消済み"}


def yen(amount: int) -> str:
    return f"¥{amount:,}"


def table(parent, columns, *, height=9):
    frame = ttk.Frame(parent)
    headers = [key for key, _ in columns]
    tree = ttk.Treeview(frame, columns=headers, show="headings", height=height,
                        selectmode="browse")
    scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)
    for key, width in columns:
        tree.heading(key, text=key)
        tree.column(key, width=width, minwidth=45, anchor="center")
    tree.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")
    return frame, tree
