class View:
    def show_main_menu(self):
        print("\n=== МЕНЮ ===")
        print("1. Manager (CRUD)")
        print("2. Client (CRUD)")
        print("3. Table (CRUD)")
        print("4. Client_Table / Бронювання (CRUD)")
        print("5. Генерація тестових даних (SQL)")
        print("6. Пошукові запити")
        print("0. Вихід")
        return input("Ваш вибір: ").strip()

    def show_crud_menu(self, title):
        print(f"\n--- {title} ---")
        print("1. Переглянути  2. Додати  3. Редагувати  4. Видалити  0. Назад")
        return input("Дія: ").strip()

    def show_gen_menu(self):
        print("\n--- Генерація даних ---")
        print("1. Manager  2. Table  3. Client  4. Client_Table  0. Назад")
        return input("Таблиця: ").strip()

    def show_search_menu(self):
        print("\n--- Пошук ---")
        print("1. Клієнти + Менеджери (LIKE, діапазон зміни, True/False)")
        print("2. Бронювання + Клієнти + Столики (діапазон дат, діапазон місць, LIKE)")
        print("3. Статистика по менеджерах і зонах (GROUP BY + HAVING)")
        print("0. Назад")
        return input("Запит: ").strip()

    def show_rows(self, headers, rows):
        if not rows:
            print("Записів не знайдено.")
            return
        print(" | ".join(headers))
        print("-" * 60)
        for row in rows:
            print(" | ".join("NULL" if v is None else str(v) for v in row))

    def show_message(self, text):
        print(text)

    def get_int(self, prompt, allow_empty=False):
        while True:
            val = input(prompt).strip()
            if allow_empty and val == "":
                return None
            try:
                return int(val)
            except ValueError:
                print("Введіть ціле число.")

    def get_str(self, prompt):
        while True:
            val = input(prompt).strip()
            if val:
                return val
            print("Поле не може бути порожнім.")

    def get_bool(self, prompt):
        while True:
            val = input(prompt).strip().lower()
            if val in ("true", "1", "так"):
                return True
            if val in ("false", "0", "ні"):
                return False
            print("Введіть True або False.")