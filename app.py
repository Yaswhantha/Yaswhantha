import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk


class InventoryDashboard(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()

        self.title("Inventory Management Dashboard")
        self.geometry("1280x760")
        self.minsize(1080, 640)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.inventory: list[dict[str, str]] = []
        self.selected_row_id: str | None = None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_main_content()

    def _build_sidebar(self) -> None:
        sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsw")
        sidebar.grid_rowconfigure(7, weight=1)

        ctk.CTkLabel(
            sidebar,
            text="StockFlow",
            font=ctk.CTkFont(size=28, weight="bold"),
        ).grid(row=0, column=0, padx=24, pady=(28, 12), sticky="w")

        ctk.CTkLabel(
            sidebar,
            text="Inventory Control Center",
            text_color="gray75",
            font=ctk.CTkFont(size=13),
        ).grid(row=1, column=0, padx=24, pady=(0, 25), sticky="w")

        for i, item in enumerate(["Dashboard", "Inventory", "Suppliers", "Reports", "Settings"], start=2):
            btn = ctk.CTkButton(
                sidebar,
                text=item,
                anchor="w",
                fg_color="transparent" if item != "Inventory" else "#1f6aa5",
                hover_color="#1f6aa5",
                height=40,
            )
            btn.grid(row=i, column=0, padx=16, pady=6, sticky="ew")

        ctk.CTkLabel(
            sidebar,
            text="Theme",
            text_color="gray75",
            font=ctk.CTkFont(size=12),
        ).grid(row=8, column=0, padx=24, pady=(16, 4), sticky="w")

        appearance = ctk.CTkOptionMenu(
            sidebar,
            values=["Dark", "Light", "System"],
            command=lambda mode: ctk.set_appearance_mode(mode.lower()),
        )
        appearance.set("Dark")
        appearance.grid(row=9, column=0, padx=16, pady=(0, 24), sticky="ew")

    def _build_main_content(self) -> None:
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(
            container,
            text="Inventory Dashboard",
            font=ctk.CTkFont(size=30, weight="bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, 14))

        self._build_metrics_row(container)
        self._build_inventory_panel(container)

    def _build_metrics_row(self, parent: ctk.CTkFrame) -> None:
        metrics_frame = ctk.CTkFrame(parent, fg_color="transparent")
        metrics_frame.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        for i in range(4):
            metrics_frame.grid_columnconfigure(i, weight=1)

        self.metric_total = self._metric_card(metrics_frame, 0, "Total Items", "0")
        self.metric_stock = self._metric_card(metrics_frame, 1, "In Stock Units", "0")
        self.metric_value = self._metric_card(metrics_frame, 2, "Inventory Value", "$0.00")
        self.metric_low = self._metric_card(metrics_frame, 3, "Low Stock Alerts", "0")

    def _metric_card(self, parent: ctk.CTkFrame, col: int, title: str, value: str) -> ctk.CTkLabel:
        card = ctk.CTkFrame(parent)
        card.grid(row=0, column=col, sticky="ew", padx=6)
        ctk.CTkLabel(card, text=title, text_color="gray75", font=ctk.CTkFont(size=12)).pack(
            anchor="w", padx=16, pady=(14, 4)
        )
        value_label = ctk.CTkLabel(card, text=value, font=ctk.CTkFont(size=25, weight="bold"))
        value_label.pack(anchor="w", padx=16, pady=(0, 14))
        return value_label

    def _build_inventory_panel(self, parent: ctk.CTkFrame) -> None:
        panel = ctk.CTkFrame(parent)
        panel.grid(row=2, column=0, sticky="nsew")
        panel.grid_columnconfigure(0, weight=3)
        panel.grid_columnconfigure(1, weight=2)
        panel.grid_rowconfigure(0, weight=1)

        self._build_table_section(panel)
        self._build_form_section(panel)

    def _build_table_section(self, parent: ctk.CTkFrame) -> None:
        table_frame = ctk.CTkFrame(parent)
        table_frame.grid(row=0, column=0, sticky="nsew", padx=(12, 6), pady=12)
        table_frame.grid_rowconfigure(2, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            table_frame,
            text="Inventory Records",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=14, pady=(14, 6))

        search_bar = ctk.CTkEntry(table_frame, placeholder_text="Search by item, SKU, category, or supplier")
        search_bar.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 10))
        search_bar.bind("<KeyRelease>", lambda _event: self._refresh_tree(search_bar.get().strip().lower()))

        columns = ("item", "sku", "category", "qty", "price", "supplier", "reorder")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse", height=16)
        for col, width in {
            "item": 150,
            "sku": 95,
            "category": 110,
            "qty": 70,
            "price": 80,
            "supplier": 120,
            "reorder": 90,
        }.items():
            self.tree.heading(col, text=col.upper())
            self.tree.column(col, width=width, anchor="center")

        self.tree.grid(row=2, column=0, sticky="nsew", padx=14, pady=(0, 14))
        self.tree.bind("<<TreeviewSelect>>", self._select_from_tree)

    def _build_form_section(self, parent: ctk.CTkFrame) -> None:
        form_frame = ctk.CTkFrame(parent)
        form_frame.grid(row=0, column=1, sticky="nsew", padx=(6, 12), pady=12)
        form_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            form_frame,
            text="Item Form",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(16, 12))

        self.fields: dict[str, ctk.CTkEntry] = {}
        labels = {
            "item": "Item Name",
            "sku": "SKU",
            "category": "Category",
            "qty": "Quantity",
            "price": "Unit Price",
            "supplier": "Supplier",
            "reorder": "Reorder Level",
        }

        for row, (key, label) in enumerate(labels.items(), start=1):
            ctk.CTkLabel(form_frame, text=label).grid(row=row, column=0, sticky="w", padx=16, pady=(0, 4))
            entry = ctk.CTkEntry(form_frame, placeholder_text=f"Enter {label.lower()}")
            entry.grid(row=row + 1, column=0, sticky="ew", padx=16, pady=(0, 10))
            self.fields[key] = entry

        button_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        button_frame.grid(row=20, column=0, sticky="ew", padx=16, pady=(10, 16))
        button_frame.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkButton(button_frame, text="Add Item", command=self.add_item).grid(
            row=0, column=0, padx=(0, 6), pady=(0, 8), sticky="ew"
        )
        ctk.CTkButton(button_frame, text="Update", command=self.update_item, fg_color="#7a5cff").grid(
            row=0, column=1, padx=(6, 0), pady=(0, 8), sticky="ew"
        )
        ctk.CTkButton(button_frame, text="Delete", command=self.delete_item, fg_color="#a03939").grid(
            row=1, column=0, padx=(0, 6), sticky="ew"
        )
        ctk.CTkButton(button_frame, text="Clear", command=self.clear_form, fg_color="#4b5563").grid(
            row=1, column=1, padx=(6, 0), sticky="ew"
        )

    def _get_form_data(self) -> dict[str, str] | None:
        item = {key: field.get().strip() for key, field in self.fields.items()}
        required = ["item", "sku", "category", "qty", "price", "supplier", "reorder"]
        if any(not item[k] for k in required):
            messagebox.showwarning("Missing Data", "Please fill all form fields.")
            return None

        if not item["qty"].isdigit() or not item["reorder"].isdigit():
            messagebox.showerror("Invalid Number", "Quantity and reorder level must be whole numbers.")
            return None

        try:
            float(item["price"])
        except ValueError:
            messagebox.showerror("Invalid Number", "Unit price must be a valid number.")
            return None

        return item

    def add_item(self) -> None:
        data = self._get_form_data()
        if not data:
            return

        self.inventory.append(data)
        self.clear_form()
        self._refresh_tree()
        self._refresh_metrics()

    def update_item(self) -> None:
        if self.selected_row_id is None:
            messagebox.showinfo("Select Item", "Choose an item in the table before updating.")
            return

        data = self._get_form_data()
        if not data:
            return

        index = int(self.selected_row_id)
        self.inventory[index] = data
        self._refresh_tree()
        self._refresh_metrics()

    def delete_item(self) -> None:
        if self.selected_row_id is None:
            messagebox.showinfo("Select Item", "Choose an item to delete.")
            return

        index = int(self.selected_row_id)
        del self.inventory[index]

        self.selected_row_id = None
        self.clear_form()
        self._refresh_tree()
        self._refresh_metrics()

    def clear_form(self) -> None:
        for field in self.fields.values():
            field.delete(0, tk.END)

    def _refresh_tree(self, filter_text: str = "") -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)

        for index, item in enumerate(self.inventory):
            data_row = (
                item["item"],
                item["sku"],
                item["category"],
                item["qty"],
                f"${float(item['price']):,.2f}",
                item["supplier"],
                item["reorder"],
            )

            if filter_text and not any(filter_text in value.lower() for value in map(str, data_row)):
                continue

            self.tree.insert("", tk.END, iid=str(index), values=data_row)

    def _select_from_tree(self, _event: tk.Event) -> None:
        selected = self.tree.focus()
        if not selected:
            return

        self.selected_row_id = selected
        item = self.inventory[int(selected)]

        for key, field in self.fields.items():
            field.delete(0, tk.END)
            field.insert(0, item[key])

    def _refresh_metrics(self) -> None:
        total_items = len(self.inventory)
        total_stock = sum(int(item["qty"]) for item in self.inventory)
        total_value = sum(int(item["qty"]) * float(item["price"]) for item in self.inventory)
        low_stock = sum(1 for item in self.inventory if int(item["qty"]) <= int(item["reorder"]))

        self.metric_total.configure(text=str(total_items))
        self.metric_stock.configure(text=str(total_stock))
        self.metric_value.configure(text=f"${total_value:,.2f}")
        self.metric_low.configure(text=str(low_stock))


if __name__ == "__main__":
    app = InventoryDashboard()
    app.mainloop()
