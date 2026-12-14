class Controller:
    def __init__(self, model, view):
        self.model = model
        self.view = view

    def run(self):
        while True:
            choice = self.view.show_main_menu()
            if choice == "1":
                self.menu_managers()
            elif choice == "2":
                self.menu_clients()
            elif choice == "3":
                self.menu_tables()
            elif choice == "4":
                self.menu_bookings()
            elif choice == "5":
                self.menu_generate()
            elif choice == "6":
                self.menu_search()
            elif choice == "0":
                self.model.close()
                self.view.show_message("До побачення!")
                break
            else:
                self.view.show_message("Невірний пункт меню.")

    def _print_result(self, ok, data, success_text):
        if not ok:
            self.view.show_message(data)
        elif data == 0:
            self.view.show_message("Запис із таким ID не знайдено (змінено рядків: 0).")
        else:
            self.view.show_message(f"{success_text} (змінено рядків: {data})")

    def menu_managers(self):
        act = self.view.show_crud_menu("Manager")
        if act == "1":
            ok, data = self.model.get_managers()
            self.view.show_rows(["manager_id", "email", "shift", "position"], data) if ok else self.view.show_message(data)
        elif act == "2":
            ok, data = self.model.add_manager(
                self.view.get_int("manager_id: "),
                self.view.get_str("email: "),
                self.view.get_int("shift (1-3): "),
                self.view.get_str("position: "),
            )
            self._print_result(ok, data, "Менеджера додано")
        elif act == "3":
            ok, data = self.model.update_manager(
                self.view.get_int("manager_id: "),
                self.view.get_str("новий email: "),
                self.view.get_int("нова shift: "),
                self.view.get_str("нова position: "),
            )
            self._print_result(ok, data, "Менеджера оновлено")
        elif act == "4":
            ok, data = self.model.delete_manager(self.view.get_int("manager_id: "))
            self._print_result(ok, data, "Менеджера видалено")

    def menu_clients(self):
        act = self.view.show_crud_menu("Client")
        if act == "1":
            ok, data = self.model.get_clients()
            self.view.show_rows(["client_id", "name", "phone_num", "manager_id"], data) if ok else self.view.show_message(data)
        elif act == "2":
            ok, data = self.model.add_client(
                self.view.get_int("client_id: "),
                self.view.get_str("name (ПІБ): "),
                self.view.get_int("phone_num (9 цифр, напр. 671234567): "),
                self.view.get_int("manager_id (Enter для NULL): ", allow_empty=True),
            )
            self._print_result(ok, data, "Клієнта додано")
        elif act == "3":
            ok, data = self.model.update_client(
                self.view.get_int("client_id: "),
                self.view.get_str("нове name: "),
                self.view.get_int("новий phone_num: "),
                self.view.get_int("новий manager_id (Enter для NULL): ", allow_empty=True),
            )
            self._print_result(ok, data, "Клієнта оновлено")
        elif act == "4":
            ok, data = self.model.delete_client(self.view.get_int("client_id: "))
            self._print_result(ok, data, "Клієнта видалено")

    def menu_tables(self):
        act = self.view.show_crud_menu("Table")
        if act == "1":
            ok, data = self.model.get_tables()
            self.view.show_rows(["table_id", "number", "num_of_seats", "section"], data) if ok else self.view.show_message(data)
        elif act == "2":
            ok, data = self.model.add_table(
                self.view.get_int("table_id: "),
                self.view.get_int("number: "),
                self.view.get_int("num_of_seats: "),
                self.view.get_str("section: "),
            )
            self._print_result(ok, data, "Столик додано")
        elif act == "3":
            ok, data = self.model.update_table(
                self.view.get_int("table_id: "),
                self.view.get_int("новий number: "),
                self.view.get_int("нова num_of_seats: "),
                self.view.get_str("нова section: "),
            )
            self._print_result(ok, data, "Столик оновлено")
        elif act == "4":
            ok, data = self.model.delete_table(self.view.get_int("table_id: "))
            self._print_result(ok, data, "Столик видалено")

    def menu_bookings(self):
        act = self.view.show_crud_menu("Client_Table")
        if act == "1":
            ok, data = self.model.get_bookings()
            self.view.show_rows(["Client_client_id", "Table_table_id", "date"], data) if ok else self.view.show_message(data)
        elif act == "2":
            ok, data = self.model.add_booking(
                self.view.get_int("Client_client_id: "),
                self.view.get_int("Table_table_id: "),
                self.view.get_str("date (YYYY-MM-DD): "),
            )
            self._print_result(ok, data, "Бронювання додано")
        elif act == "3":
            ok, data = self.model.update_booking(
                self.view.get_int("Client_client_id: "),
                self.view.get_int("Table_table_id: "),
                self.view.get_str("стара дата (YYYY-MM-DD): "),
                self.view.get_str("нова дата (YYYY-MM-DD): "),
            )
            self._print_result(ok, data, "Бронювання оновлено")
        elif act == "4":
            ok, data = self.model.delete_booking(
                self.view.get_int("Client_client_id: "),
                self.view.get_int("Table_table_id: "),
                self.view.get_str("date (YYYY-MM-DD): "),
            )
            self._print_result(ok, data, "Бронювання видалено")

    def menu_generate(self):
        choice = self.view.show_gen_menu()
        if choice not in ("1", "2", "3", "4"):
            return
        count = self.view.get_int("Скільки записів згенерувати: ")
        if choice == "1":
            ok, data = self.model.generate_managers(count)
        elif choice == "2":
            ok, data = self.model.generate_tables(count)
        elif choice == "3":
            ok, data = self.model.generate_clients(count)
        else:
            ok, data = self.model.generate_bookings(count)
        self._print_result(ok, data, "Генерацію завершено")

    def menu_search(self):
        choice = self.view.show_search_menu()
        if choice == "1":
            name_like = self.view.get_str("Шаблон ПІБ (напр. %Ковал% або %): ")
            has_mgr = self.view.get_bool("Є менеджер? (True/False): ")
            s_min = self.view.get_int("Зміна від: ") if has_mgr else 1
            s_max = self.view.get_int("Зміна до: ") if has_mgr else 10
            ok, data, ms = self.model.search_clients_managers(name_like, s_min, s_max, has_mgr)
            if ok:
                self.view.show_rows(["client_id", "name", "phone_num", "manager_id", "position", "shift"], data)
                self.view.show_message(f"Час виконання: {ms:.2f} мс")
            else:
                self.view.show_message(data)

        elif choice == "2":
            d1 = self.view.get_str("Дата від (YYYY-MM-DD): ")
            d2 = self.view.get_str("Дата до (YYYY-MM-DD): ")
            s1 = self.view.get_int("Місць від: ")
            s2 = self.view.get_int("Місць до: ")
            sec = self.view.get_str("Шаблон зони (напр. %VIP% або %): ")
            ok, data, ms = self.model.search_bookings(d1, d2, s1, s2, sec)
            if ok:
                self.view.show_rows(["date", "name", "number", "num_of_seats", "section"], data)
                self.view.show_message(f"Час виконання: {ms:.2f} мс")
            else:
                self.view.show_message(data)

        elif choice == "3":
            d1 = self.view.get_str("Дата від (YYYY-MM-DD): ")
            d2 = self.view.get_str("Дата до (YYYY-MM-DD): ")
            pos = self.view.get_str("Шаблон посади (напр. %Адмін% або %): ")
            min_cnt = self.view.get_int("Мін. кількість бронювань: ")
            ok, data, ms = self.model.search_stats_by_manager(d1, d2, pos, min_cnt)
            if ok:
                self.view.show_rows(["manager_id", "email", "position", "section", "total_bookings"], data)
                self.view.show_message(f"Час виконання: {ms:.2f} мс")
            else:
                self.view.show_message(data)