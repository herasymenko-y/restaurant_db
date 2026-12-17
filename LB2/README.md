# Лабораторна робота №2 — Об’єктно-реляційне відображення, індексація та тригери PostgreSQL

**Варіант:** 3 (індекси: **GIN, Hash**; тригер: **BEFORE DELETE, UPDATE**)  
**Звіт (Google Docs):** [https://docs.google.com/document/d/19STEgh9d7sDWt54_cHaMna63gn84vUTj/edit?usp=sharing&ouid=118273369520631936949&rtpof=true&sd=true]

## Короткий опис завдання

1. Створено ORM-реалізацію компонента `Model` для застосунку бронювання столиків у ресторані засобами **SQLAlchemy 2.x** зі збереженням інтерфейсу (`View` та `Controller` працюють без змін).
2. Проведено дослідження ефективності індексів **Hash** (`phone_num`) та **GIN** (`to_tsvector('simple', name)`) у PostgreSQL на таблиці з 100 000 записів за допомогою `EXPLAIN (ANALYZE, BUFFERS)`.
3. Розроблено та перевірено тригерну функцію PL/pgSQL і тригер **BEFORE UPDATE OR DELETE** на таблиці `Manager` із використанням `NEW`, `OLD`, `TG_OP`, `IF`, курсора та блоку `EXCEPTION`.

## Структура репозиторію

- `main.py` — точка входу застосунку (MVC).
- `model.py` — реалізація компонента `Model` засобами SQLAlchemy 2.x ORM.
- `view.py` — консольний інтерфейс користувача.
- `controller.py` — логіка взаємодії між `View` і `Model`.
- `indexes.sql` — DDL створення індексів Hash і GIN та тестові запити з `EXPLAIN (ANALYZE, BUFFERS)`.
- `trigger.sql` — створення таблиці журналу, тригерної функції, тригера та тестових сценаріїв.
- `requirements.txt` — залежності проєкту (`psycopg[binary]`, `python-dotenv`, `SQLAlchemy>=2.0`).
- `.env.example` — шаблон параметрів підключення до PostgreSQL.


