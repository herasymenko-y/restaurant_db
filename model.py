import os
import time
import psycopg
from psycopg import errors
from dotenv import load_dotenv

load_dotenv()


class Model:
    def __init__(self):
        self.conn = psycopg.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
            dbname=os.getenv("DB_NAME", "restaurant_db"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", ""),
        )

    def close(self):
        self.conn.close()

    def _format_error(self, e, sql=""):
        if isinstance(e, errors.UniqueViolation):
            return "Помилка: запис із таким первинним ключем уже існує."
        if isinstance(e, errors.ForeignKeyViolation):
            if sql.strip().upper().startswith("DELETE"):
                return "Помилка: неможливо видалити запис, бо на нього посилається інша таблиця (ON DELETE NO ACTION)."
            return "Помилка: вказаний зовнішній ключ не існує у батьківській таблиці."
        if isinstance(e, errors.NotNullViolation):
            return "Помилка: обов'язкове поле не може бути порожнім (NOT NULL)."
        if isinstance(e, errors.NumericValueOutOfRange):
            return "Помилка: число занадто велике для типу integer (максимум 2147483647)."
        if isinstance(e, errors.InvalidTextRepresentation):
            return "Помилка: неправильний формат числа або дати (потрібно YYYY-MM-DD)."
        return "Помилка виконання запиту в базі даних."

    def _execute(self, sql, params=None, fetch=False):
        try:
            with self.conn.cursor() as cur:
                cur.execute(sql, params)
                result = cur.fetchall() if fetch else cur.rowcount
            self.conn.commit()
            return True, result
        except psycopg.Error as e:
            self.conn.rollback()
            return False, self._format_error(e, sql)

    # CRUD: Manager
    def get_managers(self, limit=30):
        sql = 'SELECT manager_id, email, shift, "position" FROM public."Manager" ORDER BY manager_id LIMIT %s;'
        return self._execute(sql, (limit,), fetch=True)

    def add_manager(self, manager_id, email, shift, position):
        sql = 'INSERT INTO public."Manager" (manager_id, email, shift, "position") VALUES (%s, %s, %s, %s);'
        return self._execute(sql, (manager_id, email, shift, position))

    def update_manager(self, manager_id, email, shift, position):
        sql = 'UPDATE public."Manager" SET email = %s, shift = %s, "position" = %s WHERE manager_id = %s;'
        return self._execute(sql, (email, shift, position, manager_id))

    def delete_manager(self, manager_id):
        sql = 'DELETE FROM public."Manager" WHERE manager_id = %s;'
        return self._execute(sql, (manager_id,))

    # CRUD: Client
    def get_clients(self, limit=30):
        sql = 'SELECT client_id, name, phone_num, manager_id FROM public."Client" ORDER BY client_id LIMIT %s;'
        return self._execute(sql, (limit,), fetch=True)

    def add_client(self, client_id, name, phone_num, manager_id):
        sql = 'INSERT INTO public."Client" (client_id, name, phone_num, manager_id) VALUES (%s, %s, %s, %s);'
        return self._execute(sql, (client_id, name, phone_num, manager_id))

    def update_client(self, client_id, name, phone_num, manager_id):
        sql = 'UPDATE public."Client" SET name = %s, phone_num = %s, manager_id = %s WHERE client_id = %s;'
        return self._execute(sql, (name, phone_num, manager_id, client_id))

    def delete_client(self, client_id):
        sql = 'DELETE FROM public."Client" WHERE client_id = %s;'
        return self._execute(sql, (client_id,))

    # CRUD: Table
    def get_tables(self, limit=30):
        sql = 'SELECT table_id, "number", num_of_seats, section FROM public."Table" ORDER BY table_id LIMIT %s;'
        return self._execute(sql, (limit,), fetch=True)

    def add_table(self, table_id, number, num_of_seats, section):
        sql = 'INSERT INTO public."Table" (table_id, "number", num_of_seats, section) VALUES (%s, %s, %s, %s);'
        return self._execute(sql, (table_id, number, num_of_seats, section))

    def update_table(self, table_id, number, num_of_seats, section):
        sql = 'UPDATE public."Table" SET "number" = %s, num_of_seats = %s, section = %s WHERE table_id = %s;'
        return self._execute(sql, (number, num_of_seats, section, table_id))

    def delete_table(self, table_id):
        sql = 'DELETE FROM public."Table" WHERE table_id = %s;'
        return self._execute(sql, (table_id,))

    # CRUD: Client_Table 
    def get_bookings(self, limit=30):
        sql = 'SELECT "Client_client_id", "Table_table_id", date FROM public."Client_Table" ORDER BY date DESC LIMIT %s;'
        return self._execute(sql, (limit,), fetch=True)

    def add_booking(self, client_id, table_id, booking_date):
        sql = 'INSERT INTO public."Client_Table" ("Client_client_id", "Table_table_id", date) VALUES (%s, %s, %s);'
        return self._execute(sql, (client_id, table_id, booking_date))

    def update_booking(self, client_id, table_id, old_date, new_date):
        sql = '''
            UPDATE public."Client_Table"
            SET date = %s
            WHERE "Client_client_id" = %s AND "Table_table_id" = %s AND date = %s;
        '''
        return self._execute(sql, (new_date, client_id, table_id, old_date))

    def delete_booking(self, client_id, table_id, booking_date):
        sql = '''
            DELETE FROM public."Client_Table"
            WHERE "Client_client_id" = %s AND "Table_table_id" = %s AND date = %s;
        '''
        return self._execute(sql, (client_id, table_id, booking_date))

    # Пакетна генерація даних засобами SQL 
    def generate_managers(self, count):
        sql = '''
            WITH base AS (SELECT COALESCE(MAX(manager_id), 0) AS max_id FROM public."Manager")
            INSERT INTO public."Manager" (manager_id, email, shift, "position")
            SELECT
                base.max_id + gs,
                'mgr_' || (base.max_id + gs) || '_' || chr(trunc(97 + random() * 25)::int) || '@rest.ua',
                trunc(1 + random() * 3)::int,
                (ARRAY['Адміністратор', 'Старший менеджер', 'Хостес', 'Керуючий'])[trunc(1 + random() * 4)::int]
            FROM generate_series(1, %s) AS gs
            CROSS JOIN base;
        '''
        return self._execute(sql, (count,))

    def generate_tables(self, count):
        sql = '''
            WITH base AS (SELECT COALESCE(MAX(table_id), 0) AS max_id FROM public."Table")
            INSERT INTO public."Table" (table_id, "number", num_of_seats, section)
            SELECT
                base.max_id + gs,
                trunc(1 + random() * 200)::int,
                (ARRAY[2, 4, 6, 8, 10])[trunc(1 + random() * 5)::int],
                (ARRAY['Основний зал', 'Тераса', 'VIP', 'Бар'])[trunc(1 + random() * 4)::int]
            FROM generate_series(1, %s) AS gs
            CROSS JOIN base;
        '''
        return self._execute(sql, (count,))

    def generate_clients(self, count):
        sql = '''
            WITH base AS (SELECT COALESCE(MAX(client_id), 0) AS max_id FROM public."Client"),
                 mgr  AS (SELECT array_agg(manager_id) AS ids, COUNT(*) AS cnt FROM public."Manager")
            INSERT INTO public."Client" (client_id, name, phone_num, manager_id)
            SELECT
                base.max_id + gs,
                (ARRAY['Олександр', 'Марія', 'Іван', 'Анна', 'Дмитро', 'Олена'])[trunc(1 + random() * 6)::int]
                || ' ' ||
                (ARRAY['Коваленко', 'Шевченко', 'Бондаренко', 'Мельник', 'Ткаченко'])[trunc(1 + random() * 5)::int],
                500000000 + trunc(random() * 499999999)::int,
                CASE
                    WHEN mgr.cnt > 0 AND random() >= 0.15 THEN mgr.ids[trunc(1 + random() * mgr.cnt)::int]
                    ELSE NULL
                END
            FROM generate_series(1, %s) AS gs
            CROSS JOIN base
            CROSS JOIN mgr;
        '''
        return self._execute(sql, (count,))

    def generate_bookings(self, count):
        sql = '''
            WITH c AS (SELECT array_agg(client_id) AS ids, COUNT(*) AS cnt FROM public."Client"),
                 t AS (SELECT array_agg(table_id)  AS ids, COUNT(*) AS cnt FROM public."Table")
            INSERT INTO public."Client_Table" ("Client_client_id", "Table_table_id", date)
            SELECT
                c.ids[trunc(1 + random() * c.cnt)::int],
                t.ids[trunc(1 + random() * t.cnt)::int],
                (timestamp '2024-01-01 00:00:00' + random() * (timestamp '2026-12-31 00:00:00' - timestamp '2024-01-01 00:00:00'))::date
            FROM generate_series(1, %s) AS gs
            CROSS JOIN c
            CROSS JOIN t
            WHERE c.cnt > 0 AND t.cnt > 0
            ON CONFLICT ("Client_client_id", "Table_table_id", date) DO NOTHING;
        '''
        return self._execute(sql, (count,))

    # 3 пошукові запити з заміром часу (мс) 
    def _timed_search(self, sql, params):
        start = time.perf_counter()
        ok, data = self._execute(sql, params, fetch=True)
        elapsed_ms = (time.perf_counter() - start) * 1000
        return ok, data, elapsed_ms

    def search_clients_managers(self, name_like, shift_min, shift_max, has_manager):
        sql = '''
            SELECT c.client_id, c.name, c.phone_num, m.manager_id, m."position", m.shift
            FROM public."Client" c
            LEFT JOIN public."Manager" m ON c.manager_id = m.manager_id
            WHERE c.name ILIKE %s
              AND (
                  (%s IS TRUE  AND c.manager_id IS NOT NULL AND m.shift BETWEEN %s AND %s)
               OR (%s IS FALSE AND c.manager_id IS NULL)
              )
            ORDER BY c.client_id
            LIMIT 30;
        '''
        return self._timed_search(sql, (name_like, has_manager, shift_min, shift_max, has_manager))

    def search_bookings(self, date_from, date_to, seats_min, seats_max, section_like):
        sql = '''
            SELECT ct.date, c.name, t."number", t.num_of_seats, t.section
            FROM public."Client_Table" ct
            JOIN public."Client" c ON ct."Client_client_id" = c.client_id
            JOIN public."Table" t  ON ct."Table_table_id" = t.table_id
            WHERE ct.date BETWEEN %s AND %s
              AND t.num_of_seats BETWEEN %s AND %s
              AND t.section ILIKE %s
            ORDER BY ct.date DESC
            LIMIT 30;
        '''
        return self._timed_search(sql, (date_from, date_to, seats_min, seats_max, section_like))

    def search_stats_by_manager(self, date_from, date_to, position_like, min_bookings):
        sql = '''
            SELECT m.manager_id, m.email, m."position", t.section, COUNT(*) AS total_bookings
            FROM public."Manager" m
            JOIN public."Client" c        ON c.manager_id = m.manager_id
            JOIN public."Client_Table" ct ON ct."Client_client_id" = c.client_id
            JOIN public."Table" t         ON ct."Table_table_id" = t.table_id
            WHERE ct.date BETWEEN %s AND %s
              AND m."position" ILIKE %s
            GROUP BY m.manager_id, m.email, m."position", t.section
            HAVING COUNT(*) >= %s
            ORDER BY total_bookings DESC;
        '''
        return self._timed_search(sql, (date_from, date_to, position_like, min_bookings))