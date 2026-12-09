"""Simple Windows desktop interface for multiple linear regression."""

import math
import tkinter as tk
from tkinter import messagebox, ttk


def solve_linear_system(matrix, vector):
    """Solve a square linear system with Gauss-Jordan elimination."""
    size = len(vector)
    augmented = [list(map(float, matrix[i])) + [float(vector[i])] for i in range(size)]
    for column in range(size):
        pivot = max(range(column, size), key=lambda row: abs(augmented[row][column]))
        if abs(augmented[pivot][column]) < 1e-12:
            raise ValueError("البيانات لا تكفي لحساب حل فريد. تأكد من اختلاف قيم المتغيرات.")
        augmented[column], augmented[pivot] = augmented[pivot], augmented[column]
        divisor = augmented[column][column]
        augmented[column] = [value / divisor for value in augmented[column]]
        for row in range(size):
            if row == column:
                continue
            factor = augmented[row][column]
            augmented[row] = [a - factor * b for a, b in zip(augmented[row], augmented[column])]
    return [augmented[i][-1] for i in range(size)]


class RegressionApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("تحليل الانحدار الخطي المتعدد")
        self.geometry("900x700")
        self.minsize(700, 560)
        self.configure(bg="#f3f6fa")
        self.entries = []
        self._build_ui()

    def _build_ui(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TLabel", background="#f3f6fa", font=("Segoe UI", 10))
        style.configure("Title.TLabel", font=("Segoe UI", 19, "bold"), foreground="#17324d")
        style.configure("TButton", font=("Segoe UI", 10), padding=7)
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=28)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

        container = ttk.Frame(self, padding=18)
        container.pack(fill="both", expand=True)
        ttk.Label(container, text="تحليل الانحدار الخطي المتعدد", style="Title.TLabel").pack(anchor="e")
        ttk.Label(container, text="انقر مرتين على الخلية لإدخال رقم. املأ كل قيم X وY قبل الحساب.").pack(anchor="e", pady=(3, 14))

        settings = ttk.Frame(container)
        settings.pack(fill="x", pady=(0, 10))
        ttk.Label(settings, text="عدد المشاهدات:").pack(side="right", padx=(8, 4))
        self.n_var = tk.StringVar(value="5")
        ttk.Entry(settings, textvariable=self.n_var, width=7, justify="center").pack(side="right")
        ttk.Label(settings, text="عدد المتغيرات المستقلة:").pack(side="right", padx=(18, 4))
        self.k_var = tk.StringVar(value="1")
        ttk.Entry(settings, textvariable=self.k_var, width=7, justify="center").pack(side="right")
        ttk.Button(settings, text="إنشاء جدول البيانات", command=self.create_table).pack(side="right", padx=14)

        table_frame = ttk.Frame(container)
        table_frame.pack(fill="both", expand=True)
        self.table = ttk.Treeview(table_frame, show="headings")
        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scroll.set)
        self.table.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        actions = ttk.Frame(container)
        actions.pack(fill="x", pady=12)
        ttk.Button(actions, text="احسب الانحدار", command=self.calculate).pack(side="right")
        ttk.Label(actions, text="قيمة التنبؤ لـ Y:").pack(side="right", padx=(16, 5))
        self.prediction_var = tk.StringVar()
        ttk.Entry(actions, textvariable=self.prediction_var, width=16, justify="center").pack(side="right")

        self.results = tk.Text(container, height=11, wrap="word", font=("Consolas", 10),
                               bg="white", relief="solid", borderwidth=1, state="disabled")
        self.results.pack(fill="x")
        self.create_table()

    def create_table(self):
        try:
            n, k = int(self.n_var.get()), int(self.k_var.get())
            if n < 2 or k < 1 or n < k + 1:
                raise ValueError
            if n > 500 or k > 20:
                messagebox.showerror("قيم غير مناسبة", "الحد الأقصى 500 مشاهدة و20 متغيرًا.")
                return
        except ValueError:
            messagebox.showerror("إدخال غير صحيح", "أدخل أعدادًا صحيحة، مع n أكبر من أو يساوي k + 1.")
            return
        columns = [f"X{i + 1}" for i in range(k)] + ["Y"]
        self.table.delete(*self.table.get_children())
        self.table["columns"] = columns
        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(column, width=120, anchor="center")
        self.entries = []
        for row in range(n):
            row_entries = []
            self.table.insert("", "end", values=["" for _ in columns])
            self.entries.append(row_entries)
        self.table.bind("<Double-1>", self._edit_cell)
        self._cell_values = [["" for _ in columns] for _ in range(n)]

    def _edit_cell(self, event):
        region = self.table.identify("region", event.x, event.y)
        if region != "cell":
            return
        row_id = self.table.identify_row(event.y)
        column_id = self.table.identify_column(event.x)
        if not row_id or not column_id:
            return
        row = self.table.index(row_id)
        col = int(column_id[1:]) - 1
        box = self.table.bbox(row_id, column_id)
        if not box:
            return
        x, y, width, height = box
        editor = ttk.Entry(self.table, justify="center")
        editor.place(x=x, y=y, width=width, height=height)
        editor.insert(0, self._cell_values[row][col])
        editor.focus_set()

        def save(_event=None):
            self._cell_values[row][col] = editor.get().strip()
            values = list(self.table.item(row_id, "values"))
            values[col] = self._cell_values[row][col]
            self.table.item(row_id, values=values)
            editor.destroy()

        editor.bind("<Return>", save)
        editor.bind("<FocusOut>", save)
        editor.bind("<Escape>", lambda _event: editor.destroy())

    def calculate(self):
        try:
            n, k = int(self.n_var.get()), int(self.k_var.get())
            if len(self._cell_values) != n or any(len(row) != k + 1 for row in self._cell_values):
                raise ValueError("اضغط «إنشاء جدول البيانات» بعد تغيير عدد المشاهدات أو المتغيرات.")
            for row_index, row in enumerate(self._cell_values, start=1):
                for col_index, value in enumerate(row):
                    if not value.strip():
                        column_name = f"X{col_index + 1}" if col_index < k else "Y"
                        raise ValueError(f"الخانة {column_name} في المشاهدة رقم {row_index} فارغة. انقر عليها مرتين وأدخل رقمًا.")
            rows = [[float(value) for value in row] for row in self._cell_values]
            if any(not math.isfinite(value) for row in rows for value in row):
                raise ValueError("أكمل كل خلايا الجدول بأرقام صحيحة.")
            y = [row[-1] for row in rows]
            predictors = [row[:-1] for row in rows]
            design = [[1.0] + row for row in predictors]
            width = k + 1
            xtx = [[sum(line[i] * line[j] for line in design) for j in range(width)] for i in range(width)]
            xty = [sum(line[i] * target for line, target in zip(design, y)) for i in range(width)]
            coefficients = solve_linear_system(xtx, xty)
            fitted = [sum(a * b for a, b in zip(line, coefficients)) for line in design]
            mean_y = sum(y) / n
            sst = sum((value - mean_y) ** 2 for value in y)
            sse = sum((actual - predicted) ** 2 for actual, predicted in zip(y, fitted))
            ssr = sum((predicted - mean_y) ** 2 for predicted in fitted)
            equation = f"Ŷ = {coefficients[0]:.6g}" + "".join(
                f" {'+' if c >= 0 else '-'} {abs(c):.6g}X{i}" for i, c in enumerate(coefficients[1:], 1)
            )
            lines = ["معاملات الانحدار:"]
            lines.extend(f"  b{i} = {value:.8g}" for i, value in enumerate(coefficients))
            lines.extend(["", f"معادلة الانحدار: {equation}", "", f"SST = {sst:.8g}    SSR = {ssr:.8g}    SSE = {sse:.8g}"])
            pred_text = self.prediction_var.get().strip()
            if pred_text:
                x_new = [float(value.strip()) for value in pred_text.split(",")]
                if len(x_new) != k:
                    raise ValueError(f"أدخل {k} قيمة مفصولة بفاصلة للتنبؤ، مثل: 2" + (", 3" if k > 1 else ""))
                predicted = coefficients[0] + sum(c * value for c, value in zip(coefficients[1:], x_new))
                lines.extend(["", f"التنبؤ: Y = {predicted:.8g}"])
            self.results.configure(state="normal")
            self.results.delete("1.0", "end")
            self.results.insert("1.0", "\n".join(lines))
            self.results.configure(state="disabled")
        except (ValueError, OverflowError) as exc:
            messagebox.showerror("تعذر الحساب", str(exc) or "تأكد من صحة البيانات المدخلة.")


if __name__ == "__main__":
    RegressionApp().mainloop()
