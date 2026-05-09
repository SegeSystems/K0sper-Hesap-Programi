import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser
from dataclasses import dataclass

DAYS = 30

# Hazır PUS/NPoints değerleri.
# İstersen buradaki değerleri güncelleyebilirsin.
PREMIUM_CASH = {
    "Yok": 0,
    "Bronze": 716,
    "Gold": 1996,
    "Platinum": 2796,
    "DC": 2400,
    "EXP": 2800,
    "War": 2800,
    "Switching": 3600,
}

OTHER_CASH = {
    "genie_monthly": 5364,      # 36 adet Spirit of Genie x 149
    "hammer_monthly": 2970,     # 30 adet Genie Hammer x 99
    "auto_loot": 248,
    "vip_key": 350,
    "magic_bag": 89,
    "pet_auto_loot": 248,
}


@dataclass
class RowResult:
    daily_tl: float = 0.0
    monthly_tl: float = 0.0


class PusCalculatorApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("K0sper Hesap Programı - SegeMacro")
        self.root.geometry("760x790")
        self.root.minsize(720, 720)

        self.vars = {}
        self.output_vars = {}
        self._build_ui()
        self._bind_auto_calculate()
        self.calculate()

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill="both", expand=True)

        header = ttk.Frame(main)
        header.pack(fill="x", pady=(0, 10))

        ttk.Label(
            header,
            text="K0sper Hesap Programı",
            font=("Segoe UI", 18, "bold")
        ).pack(anchor="center")

        ttk.Label(
            header,
            text="SegeMacro",
            font=("Segoe UI", 13, "bold")
        ).pack(anchor="center", pady=(4, 0))

        site_label = tk.Label(
            header,
            text="www.segemacro.com",
            font=("Segoe UI", 15, "bold underline"),
            fg="#0645AD",
            cursor="hand2"
        )
        site_label.pack(anchor="center", pady=(4, 0))
        site_label.bind("<Button-1>", lambda event: webbrowser.open("https://www.segemacro.com"))

        top = ttk.LabelFrame(main, text="Fiyat Bilgileri", padding=10)
        top.pack(fill="x")

        self.vars["cash400"] = tk.StringVar(value="210")
        self.vars["gb_tl"] = tk.StringVar(value="420")

        ttk.Label(top, text="400 Cash fiyatı:").grid(row=0, column=0, sticky="w")
        ttk.Entry(top, width=12, textvariable=self.vars["cash400"]).grid(row=0, column=1, sticky="w", padx=(5, 15))
        ttk.Label(top, text="TL").grid(row=0, column=2, sticky="w")

        ttk.Label(top, text="1 GB fiyatı:").grid(row=0, column=3, sticky="w", padx=(25, 0))
        ttk.Entry(top, width=12, textvariable=self.vars["gb_tl"]).grid(row=0, column=4, sticky="w", padx=(5, 15))
        ttk.Label(top, text="TL").grid(row=0, column=5, sticky="w")

        ttk.Button(top, text="Hesapla", command=self.calculate).grid(row=0, column=6, sticky="e", padx=(25, 0))
        top.columnconfigure(7, weight=1)

        expenses = ttk.LabelFrame(main, text="Giderler", padding=10)
        expenses.pack(fill="x", pady=(10, 0))

        ttk.Label(expenses, text="1 Gün:", font=("Segoe UI", 9, "bold")).grid(row=0, column=2, padx=10)
        ttk.Label(expenses, text="30 Gün:", font=("Segoe UI", 9, "bold")).grid(row=0, column=4, padx=10)

        self._premium_row(expenses, 1)
        self._yes_no_row(expenses, 2, "genie", "2) Genie gideri", default="Evet")
        self._yes_no_row(expenses, 3, "hammer", "3) Genie Hammer gideri", default="Hayır")
        self._yes_no_row(expenses, 4, "auto_loot", "4) Auto Loot kullanılıyor mu?", default="Evet")
        self._yes_no_row(expenses, 5, "vip_key", "5) VIP Key kullanılıyor mu?", default="Evet")
        self._magic_bag_row(expenses, 6)
        self._yes_no_row(expenses, 7, "pet_auto_loot", "7) Pet Oto Loot kullanılıyor mu?", default="Hayır")
        self._kosp_row(expenses, 8)

        result = ttk.LabelFrame(main, text="Sonuç Giderler", padding=10)
        result.pack(fill="x", pady=(10, 0))

        self.output_vars["daily_total_tl"] = tk.StringVar(value="0.00")
        self.output_vars["monthly_total_tl"] = tk.StringVar(value="0.00")
        self.output_vars["daily_total_gb"] = tk.StringVar(value="0.00")
        self.output_vars["monthly_total_gb"] = tk.StringVar(value="0.00")

        ttk.Label(result, text="Günlük Toplam:").grid(row=0, column=0, sticky="w")
        self._readonly(result, self.output_vars["daily_total_tl"], 0, 1)
        ttk.Label(result, text="TL  (=)").grid(row=0, column=2, sticky="w", padx=4)
        self._readonly(result, self.output_vars["daily_total_gb"], 0, 3)
        ttk.Label(result, text="GB").grid(row=0, column=4, sticky="w", padx=4)

        ttk.Label(result, text="Aylık Toplam (30 gün):").grid(row=1, column=0, sticky="w", pady=(6, 0))
        self._readonly(result, self.output_vars["monthly_total_tl"], 1, 1)
        ttk.Label(result, text="TL  (=)").grid(row=1, column=2, sticky="w", padx=4, pady=(6, 0))
        self._readonly(result, self.output_vars["monthly_total_gb"], 1, 3)
        ttk.Label(result, text="GB").grid(row=1, column=4, sticky="w", padx=4, pady=(6, 0))

        profit = ttk.LabelFrame(main, text="Net Kâr", padding=10)
        profit.pack(fill="x", pady=(10, 0))

        self.vars["daily_slot_gb"] = tk.StringVar(value="0.75")
        self.output_vars["monthly_slot_gb"] = tk.StringVar(value="22.50")
        self.output_vars["daily_slot_tl"] = tk.StringVar(value="0.00")
        self.output_vars["monthly_slot_tl"] = tk.StringVar(value="0.00")
        self.output_vars["daily_net_tl"] = tk.StringVar(value="0.00")
        self.output_vars["monthly_net_tl"] = tk.StringVar(value="0.00")

        ttk.Label(profit, text="").grid(row=0, column=0, sticky="w")
        ttk.Label(profit, text="1 Gün:", font=("Segoe UI", 9, "bold")).grid(row=0, column=1, padx=10)
        ttk.Label(profit, text="30 Gün:", font=("Segoe UI", 9, "bold")).grid(row=0, column=3, padx=10)

        ttk.Label(profit, text="24 saatlik slot kazancı:").grid(row=1, column=0, sticky="w", pady=(4, 0))
        ttk.Entry(profit, width=12, textvariable=self.vars["daily_slot_gb"]).grid(row=1, column=1, sticky="w", padx=4, pady=(4, 0))
        ttk.Label(profit, text="GB").grid(row=1, column=2, sticky="w", padx=4, pady=(4, 0))
        self._readonly(profit, self.output_vars["monthly_slot_gb"], 1, 3)
        ttk.Label(profit, text="GB").grid(row=1, column=4, sticky="w", padx=4, pady=(4, 0))

        ttk.Label(profit, text="Slot kârı:").grid(row=2, column=0, sticky="w", pady=(6, 0))
        self._readonly(profit, self.output_vars["daily_slot_tl"], 2, 1)
        ttk.Label(profit, text="TL").grid(row=2, column=2, sticky="w", padx=4, pady=(6, 0))
        self._readonly(profit, self.output_vars["monthly_slot_tl"], 2, 3)
        ttk.Label(profit, text="TL").grid(row=2, column=4, sticky="w", padx=4, pady=(6, 0))

        ttk.Label(profit, text="Sonuç kâr (Gelir - Gider):").grid(row=3, column=0, sticky="w", pady=(6, 0))
        self._readonly(profit, self.output_vars["daily_net_tl"], 3, 1)
        ttk.Label(profit, text="TL").grid(row=3, column=2, sticky="w", padx=4, pady=(6, 0))
        self._readonly(profit, self.output_vars["monthly_net_tl"], 3, 3)
        ttk.Label(profit, text="TL").grid(row=3, column=4, sticky="w", padx=4, pady=(6, 0))

        status = ttk.Frame(main)
        status.pack(fill="x", pady=(8, 0))
        self.output_vars["status"] = tk.StringVar(value="Hazır.")
        ttk.Label(status, textvariable=self.output_vars["status"]).pack(anchor="w")

    def _premium_row(self, parent, row):
        ttk.Label(parent, text="1) Hangi tür Premium kullanılıyor?").grid(row=row, column=0, sticky="w", pady=(5, 0))
        self.vars["premium"] = tk.StringVar(value="DC")
        combo = ttk.Combobox(parent, width=16, state="readonly", textvariable=self.vars["premium"], values=list(PREMIUM_CASH.keys()))
        combo.grid(row=row, column=1, sticky="w", pady=(5, 0))
        self._cost_outputs(parent, "premium", row)

    def _yes_no_row(self, parent, row, key, label, default="Hayır"):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=(5, 0))
        self.vars[key] = tk.StringVar(value=default)
        combo = ttk.Combobox(parent, width=16, state="readonly", textvariable=self.vars[key], values=["Evet", "Hayır"])
        combo.grid(row=row, column=1, sticky="w", pady=(5, 0))
        self._cost_outputs(parent, key, row)

    def _magic_bag_row(self, parent, row):
        ttk.Label(parent, text="6) Magic Bag kullanılıyor mu?").grid(row=row, column=0, sticky="w", pady=(5, 0))
        self.vars["magic_bag"] = tk.StringVar(value="Hayır")
        combo = ttk.Combobox(parent, width=8, state="readonly", textvariable=self.vars["magic_bag"], values=["Evet", "Hayır"])
        combo.grid(row=row, column=1, sticky="w", pady=(5, 0))

        ttk.Label(parent, text="Adet:").grid(row=row, column=1, sticky="e", padx=(0, 45), pady=(5, 0))
        self.vars["magic_bag_count"] = tk.StringVar(value="1")
        spin = ttk.Spinbox(parent, from_=1, to=4, width=4, textvariable=self.vars["magic_bag_count"])
        spin.grid(row=row, column=1, sticky="e", pady=(5, 0))
        self._cost_outputs(parent, "magic_bag", row)

    def _kosp_row(self, parent, row):
        ttk.Label(parent, text="8) Kosp kullanılıyor mu?").grid(row=row, column=0, sticky="w", pady=(5, 0))
        self.vars["kosp"] = tk.StringVar(value="Evet")
        combo = ttk.Combobox(parent, width=8, state="readonly", textvariable=self.vars["kosp"], values=["Evet", "Hayır"])
        combo.grid(row=row, column=1, sticky="w", pady=(5, 0))

        ttk.Label(parent, text="Aylık TL:").grid(row=row, column=1, sticky="e", padx=(0, 72), pady=(5, 0))
        self.vars["kosp_monthly_tl"] = tk.StringVar(value="400")
        ttk.Entry(parent, width=8, textvariable=self.vars["kosp_monthly_tl"]).grid(row=row, column=1, sticky="e", pady=(5, 0))
        self._cost_outputs(parent, "kosp", row)

    def _cost_outputs(self, parent, key, row):
        self.output_vars[f"{key}_daily"] = tk.StringVar(value="0.00")
        self.output_vars[f"{key}_monthly"] = tk.StringVar(value="0.00")
        self._readonly(parent, self.output_vars[f"{key}_daily"], row, 2)
        ttk.Label(parent, text="TL").grid(row=row, column=3, sticky="w", padx=4)
        self._readonly(parent, self.output_vars[f"{key}_monthly"], row, 4)
        ttk.Label(parent, text="TL").grid(row=row, column=5, sticky="w", padx=4)

    def _readonly(self, parent, variable, row, column):
        entry = ttk.Entry(parent, width=12, textvariable=variable, state="readonly")
        entry.grid(row=row, column=column, sticky="w", padx=4)
        return entry

    def _bind_auto_calculate(self):
        for var in self.vars.values():
            var.trace_add("write", lambda *_: self.calculate(silent=True))
        self.root.bind("<Return>", lambda event: self.calculate())

    @staticmethod
    def _float(value, default=0.0):
        try:
            return float(str(value).replace(",", "."))
        except ValueError:
            return default

    @staticmethod
    def _fmt(value):
        return f"{value:.2f}"

    def _cash_to_monthly_tl(self, cash_amount, tl_per_cash):
        return cash_amount * tl_per_cash

    def _set_row(self, key, monthly_tl):
        daily_tl = monthly_tl / DAYS
        self.output_vars[f"{key}_daily"].set(self._fmt(daily_tl))
        self.output_vars[f"{key}_monthly"].set(self._fmt(monthly_tl))
        return RowResult(daily_tl=daily_tl, monthly_tl=monthly_tl)

    def calculate(self, silent=False):
        cash400 = self._float(self.vars["cash400"].get())
        gb_tl = self._float(self.vars["gb_tl"].get())

        if cash400 <= 0 or gb_tl <= 0:
            if not silent:
                messagebox.showerror("Hatalı giriş", "400 Cash fiyatı ve 1 GB fiyatı sıfırdan büyük olmalı.")
            return

        tl_per_cash = cash400 / 400
        rows = []

        premium_name = self.vars["premium"].get()
        premium_monthly = self._cash_to_monthly_tl(PREMIUM_CASH.get(premium_name, 0), tl_per_cash)
        rows.append(self._set_row("premium", premium_monthly))

        genie_monthly = self._cash_to_monthly_tl(OTHER_CASH["genie_monthly"], tl_per_cash) if self.vars["genie"].get() == "Evet" else 0
        rows.append(self._set_row("genie", genie_monthly))

        hammer_monthly = self._cash_to_monthly_tl(OTHER_CASH["hammer_monthly"], tl_per_cash) if self.vars["hammer"].get() == "Evet" else 0
        rows.append(self._set_row("hammer", hammer_monthly))

        auto_loot_monthly = self._cash_to_monthly_tl(OTHER_CASH["auto_loot"], tl_per_cash) if self.vars["auto_loot"].get() == "Evet" else 0
        rows.append(self._set_row("auto_loot", auto_loot_monthly))

        vip_key_monthly = self._cash_to_monthly_tl(OTHER_CASH["vip_key"], tl_per_cash) if self.vars["vip_key"].get() == "Evet" else 0
        rows.append(self._set_row("vip_key", vip_key_monthly))

        bag_count = int(max(1, self._float(self.vars["magic_bag_count"].get(), 1)))
        magic_bag_monthly = self._cash_to_monthly_tl(OTHER_CASH["magic_bag"] * bag_count, tl_per_cash) if self.vars["magic_bag"].get() == "Evet" else 0
        rows.append(self._set_row("magic_bag", magic_bag_monthly))

        pet_auto_loot_monthly = self._cash_to_monthly_tl(OTHER_CASH["pet_auto_loot"], tl_per_cash) if self.vars["pet_auto_loot"].get() == "Evet" else 0
        rows.append(self._set_row("pet_auto_loot", pet_auto_loot_monthly))

        kosp_monthly = self._float(self.vars["kosp_monthly_tl"].get()) if self.vars["kosp"].get() == "Evet" else 0
        rows.append(self._set_row("kosp", kosp_monthly))

        total_daily_tl = sum(row.daily_tl for row in rows)
        total_monthly_tl = sum(row.monthly_tl for row in rows)

        self.output_vars["daily_total_tl"].set(self._fmt(total_daily_tl))
        self.output_vars["monthly_total_tl"].set(self._fmt(total_monthly_tl))
        self.output_vars["daily_total_gb"].set(self._fmt(total_daily_tl / gb_tl))
        self.output_vars["monthly_total_gb"].set(self._fmt(total_monthly_tl / gb_tl))

        daily_slot_gb = self._float(self.vars["daily_slot_gb"].get())
        monthly_slot_gb = daily_slot_gb * DAYS
        daily_slot_tl = daily_slot_gb * gb_tl
        monthly_slot_tl = monthly_slot_gb * gb_tl
        daily_net_tl = daily_slot_tl - total_daily_tl
        monthly_net_tl = monthly_slot_tl - total_monthly_tl

        self.output_vars["monthly_slot_gb"].set(self._fmt(monthly_slot_gb))
        self.output_vars["daily_slot_tl"].set(self._fmt(daily_slot_tl))
        self.output_vars["monthly_slot_tl"].set(self._fmt(monthly_slot_tl))
        self.output_vars["daily_net_tl"].set(self._fmt(daily_net_tl))
        self.output_vars["monthly_net_tl"].set(self._fmt(monthly_net_tl))

        self.output_vars["status"].set("SegeMacro - www.segemacro.com | Hesaplandı.")


def main():
    root = tk.Tk()
    try:
        root.tk.call("source", "azure.tcl")
        root.tk.call("set_theme", "light")
    except tk.TclError:
        pass
    app = PusCalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
