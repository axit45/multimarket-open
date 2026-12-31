"""Small offline desktop viewer for MultiMarket Open."""
import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from datetime import datetime, timezone

from .analysis import describe

class Viewer:
    def __init__(self, root):
        self.root = root
        root.title("MultiMarket Open — snapshot viewer")
        root.geometry("1000x600")
        top = ttk.Frame(root, padding=12)
        top.pack(fill="x")
        ttk.Label(top, text="MultiMarket Open", font=("TkDefaultFont", 18, "bold")).pack(anchor="w")
        ttk.Label(top, text="Offline · completed sales and asking prices are separated").pack(anchor="w")
        controls = ttk.Frame(top)
        controls.pack(fill="x", pady=10)
        self.as_of = tk.StringVar(value=datetime.now(timezone.utc).isoformat(timespec="seconds"))
        ttk.Label(controls, text="As of (UTC):").pack(side="left")
        ttk.Entry(controls, textvariable=self.as_of, width=30).pack(side="left", padx=8)
        ttk.Button(controls, text="Open local JSON", command=self.open).pack(side="left")
        ttk.Button(controls, text="Export report", command=self.save).pack(side="left", padx=8)
        self.status = tk.StringVar(value="Select a normalized JSON snapshot.")
        ttk.Label(top, textvariable=self.status, wraplength=950).pack(anchor="w")
        columns = ("collection", "market", "model", "backdrop", "symbol", "currency",
                   "sale_count", "sale_median", "ask_count", "lowest_ask")
        frame = ttk.Frame(root, padding=(12, 0, 12, 12))
        frame.pack(fill="both", expand=True)
        self.table = ttk.Treeview(frame, columns=columns, show="headings")
        for col in columns:
            self.table.heading(col, text=col.replace("_", " ").title())
            self.table.column(col, width=120 if col in columns[:5] else 95, minwidth=65)
        scroll = ttk.Scrollbar(frame, orient="horizontal", command=self.table.xview)
        scroll.pack(side="bottom", fill="x")
        vert = ttk.Scrollbar(frame, orient="vertical", command=self.table.yview)
        vert.pack(side="right", fill="y")
        self.table.configure(xscrollcommand=scroll.set, yscrollcommand=vert.set)
        self.table.pack(fill="both", expand=True)
        self.report = None

    def open(self):
        path = filedialog.askopenfilename(filetypes=[("JSON snapshots", "*.json"), ("All files", "*")])
        if not path:
            return
        try:
            rows = json.loads(Path(path).read_text(encoding="utf-8-sig"))
            report = describe(rows, as_of=self.as_of.get())
        except (OSError, ValueError, TypeError) as exc:
            messagebox.showerror("Invalid snapshot", str(exc))
            return
        self.report = report
        self.table.delete(*self.table.get_children())
        for group in report["groups"]:
            self.table.insert("", "end", values=[group.get(key) if group.get(key) is not None else "—"
                                                 for key in self.table["columns"]])
        self.status.set(f"Unique sales: {report['valid_unique_sales']} · Unique asks: "
                        f"{report['valid_unique_asks']} · Rejected: {len(report['rejected'])}")

    def save(self):
        if self.report is None:
            messagebox.showinfo("No report", "Open a local JSON snapshot first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json")])
        if path:
            try:
                Path(path).write_text(json.dumps(self.report, ensure_ascii=False, indent=2), encoding="utf-8")
            except OSError as exc:
                messagebox.showerror("Save failed", str(exc))


def main():
    root = tk.Tk()
    Viewer(root)
    root.mainloop()


if __name__ == "__main__":
    main()
