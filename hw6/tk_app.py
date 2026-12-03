import tkinter as tk
from tkinter import ttk, messagebox
from calc import DISCOUNTS, check_numbers, calc_discount
import db


def refresh_history():
    # Очищаем таблицу на экране и заново загружаем строки из базы данных
    for row in history_table.get_children():
        history_table.delete(row)

    records = db.get_all_records()
    for rec in records:
        history_table.insert("", tk.END, values=rec)


def count_click():
    ok, res = check_numbers(entry_price.get(), entry_count.get())
    if not ok:
        messagebox.showerror("Ошибка", res)
        return

    price, count = res
    card = card_box.get()
    has_promo = promo_var.get()

    total, saved = calc_discount(price, count, card, has_promo)
    result_label.config(text="К оплате: " + str(total) + " руб. (скидка " + str(saved) + " руб.)")

    # Сохраняем результат в базу данных и обновляем таблицу
    db.add_record(price, count, card, has_promo, total, saved)
    refresh_history()


def clear_click():
    entry_price.delete(0, tk.END)
    entry_count.delete(0, tk.END)
    card_box.current(0)
    promo_var.set(False)
    result_label.config(text="К оплате: —")


def delete_selected():
    selected = history_table.selection()
    if not selected:
        messagebox.showwarning("Внимание", "Сначала выберите строку в таблице!")
        return

    item = history_table.item(selected[0])
    record_id = item["values"][0]
    db.delete_record(record_id)
    refresh_history()


def clear_history_click():
    answer = messagebox.askyesno("Подтверждение", "Точно удалить всю историю из базы?")
    if answer:
        db.clear_all_records()
        refresh_history()


# Создаём таблицу в базе при запуске программы
db.init_db()

# Главное окно
root = tk.Tk()
root.title("Калькулятор скидки с БД (Tkinter + SQLite)")
root.geometry("680x520")

tk.Label(root, text="Расчёт цены со скидкой", font=("Arial", 13, "bold")).pack(pady=10)

# Рамка для полей ввода
box = tk.Frame(root)
box.pack(pady=5)

tk.Label(box, text="Цена за 1 шт (руб.):").grid(row=0, column=0, sticky="w", pady=4)
entry_price = tk.Entry(box, width=22)
entry_price.grid(row=0, column=1, padx=5, pady=4)

tk.Label(box, text="Количество (шт.):").grid(row=1, column=0, sticky="w", pady=4)
entry_count = tk.Entry(box, width=22)
entry_count.grid(row=1, column=1, padx=5, pady=4)

tk.Label(box, text="Карта клиента:").grid(row=2, column=0, sticky="w", pady=4)
card_box = ttk.Combobox(box, values=list(DISCOUNTS.keys()), state="readonly", width=20)
card_box.current(0)
card_box.grid(row=2, column=1, padx=5, pady=4)

promo_var = tk.BooleanVar()
tk.Checkbutton(box, text="Есть промокод (+5%)", variable=promo_var).grid(row=3, column=0, columnspan=2, pady=5)

# Кнопки расчёта
btns = tk.Frame(root)
btns.pack(pady=8)

tk.Button(btns, text="Посчитать и сохранить", width=20, command=count_click).pack(side="left", padx=5)
tk.Button(btns, text="Очистить поля", width=15, command=clear_click).pack(side="left", padx=5)

# Результат
result_label = tk.Label(root, text="К оплате: —", font=("Arial", 11, "bold"))
result_label.pack(pady=5)

# Таблица истории из базы данных
history_frame = tk.LabelFrame(root, text="История расчётов (SQLite)", padx=8, pady=8)
history_frame.pack(fill="both", expand=True, padx=15, pady=8)

columns = ("id", "price", "count", "card", "promo", "total", "saved")
history_table = ttk.Treeview(history_frame, columns=columns, show="headings", height=7)

history_table.heading("id", text="ID")
history_table.heading("price", text="Цена")
history_table.heading("count", text="Кол-во")
history_table.heading("card", text="Карта")
history_table.heading("promo", text="Промокод")
history_table.heading("total", text="Итого")
history_table.heading("saved", text="Скидка")

history_table.column("id", width=40, anchor="center")
history_table.column("price", width=75, anchor="center")
history_table.column("count", width=60, anchor="center")
history_table.column("card", width=150, anchor="w")
history_table.column("promo", width=75, anchor="center")
history_table.column("total", width=90, anchor="center")
history_table.column("saved", width=90, anchor="center")

history_table.pack(fill="both", expand=True)

# Кнопки управления историей
db_btns = tk.Frame(root)
db_btns.pack(pady=6)

tk.Button(db_btns, text="Удалить выбранное", width=18, command=delete_selected).pack(side="left", padx=5)
tk.Button(db_btns, text="Очистить историю", width=18, command=clear_history_click).pack(side="left", padx=5)

# Загружаем сохранённые записи при старте
refresh_history()

root.mainloop()