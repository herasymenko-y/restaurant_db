import os
import time
from datetime import date
from typing import Optional

from dotenv import load_dotenv
from psycopg import errors
from sqlalchemy import Date, ForeignKey, Integer, String, create_engine, func, select, text
from sqlalchemy.engine import URL
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

load_dotenv()


class Base(DeclarativeBase):
    pass


class Manager(Base):
    __tablename__ = "Manager"
    __table_args__ = {"schema": "public"}

    manager_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=False)
    email: Mapped[str] = mapped_column(String, nullable=False)
    shift: Mapped[int] = mapped_column(Integer, nullable=False)
    position: Mapped[str] = mapped_column("position", String, nullable=False)

    clients: Mapped[list["Client"]] = relationship(back_populates="manager", passive_deletes="all")


class Client(Base):
    __tablename__ = "Client"
    __table_args__ = {"schema": "public"}

    client_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    phone_num: Mapped[int] = mapped_column(Integer, nullable=False)
    manager_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("public.Manager.manager_id", onupdate="NO ACTION", ondelete="NO ACTION"),
        nullable=True,
    )

    manager: Mapped[Optional["Manager"]] = relationship(back_populates="clients")
    bookings: Mapped[list["ClientTable"]] = relationship(back_populates="client", passive_deletes="all")


class Table(Base):
    __tablename__ = "Table"
    __table_args__ = {"schema": "public"}

    table_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=False)
    number: Mapped[int] = mapped_column("number", Integer, nullable=False)
    num_of_seats: Mapped[int] = mapped_column(Integer, nullable=False)
    section: Mapped[str] = mapped_column(String, nullable=False)

    bookings: Mapped[list["ClientTable"]] = relationship(back_populates="table", passive_deletes="all")


class ClientTable(Base):
    __tablename__ = "Client_Table"
    __table_args__ = {"schema": "public"}

    client_id: Mapped[int] = mapped_column(
        "Client_client_id",
        Integer,
        ForeignKey("public.Client.client_id", onupdate="NO ACTION", ondelete="NO ACTION"),
        primary_key=True,
    )
    table_id: Mapped[int] = mapped_column(
        "Table_table_id",
        Integer,
        ForeignKey("public.Table.table_id", onupdate="NO ACTION", ondelete="NO ACTION"),
        primary_key=True,
    )
    date: Mapped[date] = mapped_column("date", Date, primary_key=True)

    client: Mapped["Client"] = relationship(back_populates="bookings")
    table: Mapped["Table"] = relationship(back_populates="bookings")


class Model:
    def __init__(self):
        url = URL.create(
            drivername="postgresql+psycopg",
            username=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", ""),
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "5432")),
            database=os.getenv("DB_NAME", "restaurant_db"),
        )
        self.engine = create_engine(url)

    def close(self):
        self.engine.dispose()

    def _format_error(self, e, is_delete=False):
        orig = getattr(e, "orig", e)
        if isinstance(orig, errors.UniqueViolation):
            return "Помилка: запис із таким первинним ключем уже існує."
        if isinstance(orig, errors.ForeignKeyViolation):
            if is_delete:
                return "Помилка: неможливо видалити запис, бо на нього посилається інша таблиця (ON DELETE NO ACTION)."
            return "Помилка: вказаний зовнішній ключ не існує у батьківській таблиці."
        if isinstance(orig, errors.NotNullViolation):
            return "Помилка: обов'язкове поле не може бути порожнім (NOT NULL)."
        if isinstance(orig, errors.NumericValueOutOfRange):
            return "Помилка: число занадто велике для типу integer (максимум 2147483647)."
        if isinstance(orig, errors.InvalidTextRepresentation):
            return "Помилка: неправильний формат числа або дати (потрібно YYYY-MM-DD)."
        return "Помилка виконання запиту в базі даних."

    def _run_sql(self, sql, params=None):
        with Session(self.engine) as session:
            try:
                res = session.execute(text(sql), params or {})
                session.commit()
                return True, res.rowcount
            except SQLAlchemyError as e:
                session.rollback()
                return False, self._format_error(e)

    def get_managers(self, limit=30):
        with Session(self.engine) as session:
            try:
                rows = session.scalars(select(Manager).order_by(Manager.manager_id).limit(limit)).all()
                return True, [(m.manager_id, m.email, m.shift, m.position) for m in rows]
            except SQLAlchemyError as e:
                session.rollback()
                return False, self._format_error(e)

    def add_manager(self, manager_id, email, shift, position):
        with Session(self.engine) as session:
            try:
                session.add(Manager(manager_id=manager_id, email=email, shift=shift, position=position))
                session.commit()
                return True, 1
            except SQLAlchemyError as e:
                session.rollback()
                return False, self._format_error(e)

    def update_manager(self, manager_id, email, shift, position):
        with Session(self.engine) as session:
            try:
                obj = session.get(Manager, manager_id)
                if obj is None:
                    return True, 0
                obj.email = email
                obj.shift = shift
                obj.position = position
                session.commit()
                return True, 1
            except SQLAlchemyError as e:
                session.rollback()
                return False, self._format_error(e)

    def delete_manager(self, manager_id):
        with Session(self.engine) as session:
            try:
                obj = session.get(Manager, manager_id)
                if obj is None:
                    return True, 0
                session.delete(obj)
                session.commit()
                return True, 1
            except SQLAlchemyError as e:
                session.rollback()
                return False, self._format_error(e, is_delete=True)

    def get_clients(self, limit=30):
        with Session(self.engine) as session:
            try:
                rows = session.scalars(select(Client).order_by(Client.client_id).limit(limit)).all()
                return True, [(c.client_id, c.name, c.phone_num, c.manager_id) for c in rows]
            except SQLAlchemyError as e:
                session.rollback()
                return False, self._format_error(e)

    def add_client(self, client_id, name, phone_num, manager_id):
        with Session(self.engine) as session:
            try:
                session.add(Client(client_id=client_id, name=name, phone_num=phone_num, manager_id=manager_id))
                session.commit()
                return True, 1
            except SQLAlchemyError as e:
                session.rollback()
                return False, self._format_error(e)

    def update_client(self, client_id, name, phone_num, manager_id):
        with Session(self.engine) as session:
            try:
                obj = session.get(Client, client_id)
                if obj is None:
                    return True, 0
                obj.name = name
                obj.phone_num = phone_num
                obj.manager_id = manager_id
                session.commit()
                return True, 1
            except SQLAlchemyError as e:
                session.rollback()
                return False, self._format_error(e)

    def delete_client(self, client_id):
        with Session(self.engine) as session:
            try:
                obj = session.get(Client, client_id)
                if obj is None:
                    return True, 0
                session.delete(obj)
                session.commit()
                return True, 1
            except SQLAlchemyError as e:
                session.rollback()
                return False, self._format_error(e, is_delete=True)

    def get_tables(self, limit=30):
        with Session(self.engine) as session:
            try:
                rows = session.scalars(select(Table).order_by(Table.table_id).limit(limit)).all()
                return True, [(t.table_id, t.number, t.num_of_seats, t.section) for t in rows]
            except SQLAlchemyError as e:
                session.rollback()
                return False, self._format_error(e)

    def add_table(self, table_id, number, num_of_seats, section):
        with Session(self.engine) as session:
            try:
                session.add(Table(table_id=table_id, number=number, num_of_seats=num_of_seats, section=section))
                session.commit()
                return True, 1
            except SQLAlchemyError as e:
                session.rollback()
                return False, self._format_error(e)

    def update_table(self, table_id, number, num_of_seats, section):
        with Session(self.engine) as session:
            try:
                obj = session.get(Table, table_id)
                if obj is None:
                    return True, 0
                obj.number = number
                obj.num_of_seats = num_of_seats
                obj.section = section
                session.commit()
                return True, 1
            except SQLAlchemyError as e:
                session.rollback()
                return False, self._format_error(e)

    def delete_table(self, table_id):
        with Session(self.engine) as session:
            try:
                obj = session.get(Table, table_id)
                if obj is None:
                    return True, 0
                session.delete(obj)
                session.commit()
                return True, 1
            except SQLAlchemyError as e:
                session.rollback()
                return False, self._format_error(e, is_delete=True)

    def get_bookings(self, limit=30):
        with Session(self.engine) as session:
            try:
                rows = session.scalars(select(ClientTable).order_by(ClientTable.date.desc()).limit(limit)).all()
                return True, [(b.client_id, b.table_id, b.date) for b in rows]
            except SQLAlchemyError as e:
                session.rollback()
                return False, self._format_error(e)

    def add_booking(self, client_id, table_id, booking_date):
        with Session(self.engine) as session:
            try:
                session.add(ClientTable(client_id=client_id, table_id=table_id, date=booking_date))
                session.commit()
                return True, 1
            except SQLAlchemyError as e:
                session.rollback()
                return False, self._format_error(e)

    def update_booking(self, client_id, table_id, old_date, new_date):
        with Session(self.engine) as session:
            try:
                stmt = select(ClientTable).where(
                    ClientTable.client_id == client_id,
                    ClientTable.table_id == table_id,
                    ClientTable.date == old_date,
                )
                obj = session.scalar(stmt)
                if obj is None:
                    return True, 0
                obj.date = new_date
                session.commit()
                return True, 1
            except SQLAlchemyError as e:
                session.rollback()
                return False, self._format_error(e)

    def delete_booking(self, client_id, table_id, booking_date):
        with Session(self.engine) as session:
            try:
                stmt = select(ClientTable).where(
                    ClientTable.client_id == client_id,
                    ClientTable.table_id == table_id,
                    ClientTable.date == booking_date,
                )
                obj = session.scalar(stmt)
                if obj is None:
                    return True, 0
                session.delete(obj)
                session.commit()
                return True, 1
            except SQLAlchemyError as e:
                session.rollback()
                return False, self._format_error(e, is_delete=True)

    def generate_managers(self, count):
        sql = '''
            WITH base AS (SELECT COALESCE(MAX(manager_id), 0) AS max_id FROM public."Manager")
            INSERT INTO public."Manager" (manager_id, email, shift, "position")
            SELECT
                base.max_id + gs,
                'mgr_' || (base.max_id + gs) || '_' || chr(trunc(97 + random() * 25)::int) || '@rest.ua',
                trunc(1 + random() * 3)::int,
                (ARRAY['Адміністратор', 'Старший менеджер', 'Хостес', 'Керуючий'])[trunc(1 + random() * 4)::int]
            FROM generate_series(1, :count) AS gs
            CROSS JOIN base;
        '''
        return self._run_sql(sql, {"count": count})

    def generate_tables(self, count):
        sql = '''
            WITH base AS (SELECT COALESCE(MAX(table_id), 0) AS max_id FROM public."Table")
            INSERT INTO public."Table" (table_id, "number", num_of_seats, section)
            SELECT
                base.max_id + gs,
                trunc(1 + random() * 200)::int,
                (ARRAY[2, 4, 6, 8, 10])[trunc(1 + random() * 5)::int],
                (ARRAY['Основний зал', 'Тераса', 'VIP', 'Бар'])[trunc(1 + random() * 4)::int]
            FROM generate_series(1, :count) AS gs
            CROSS JOIN base;
        '''
        return self._run_sql(sql, {"count": count})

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
            FROM generate_series(1, :count) AS gs
            CROSS JOIN base
            CROSS JOIN mgr;
        '''
        return self._run_sql(sql, {"count": count})

    def generate_bookings(self, count):
        sql = '''
            WITH c AS (SELECT array_agg(client_id) AS ids, COUNT(*) AS cnt FROM public."Client"),
                 t AS (SELECT array_agg(table_id)  AS ids, COUNT(*) AS cnt FROM public."Table")
            INSERT INTO public."Client_Table" ("Client_client_id", "Table_table_id", date)
            SELECT
                c.ids[trunc(1 + random() * c.cnt)::int],
                t.ids[trunc(1 + random() * t.cnt)::int],
                (timestamp '2024-01-01 00:00:00' + random() * (timestamp '2026-12-31 00:00:00' - timestamp '2024-01-01 00:00:00'))::date
            FROM generate_series(1, :count) AS gs
            CROSS JOIN c
            CROSS JOIN t
            WHERE c.cnt > 0 AND t.cnt > 0
            ON CONFLICT ("Client_client_id", "Table_table_id", date) DO NOTHING;
        '''
        return self._run_sql(sql, {"count": count})

    def _timed_orm(self, stmt):
        start = time.perf_counter()
        with Session(self.engine) as session:
            try:
                rows = [tuple(r) for r in session.execute(stmt).all()]
                elapsed_ms = (time.perf_counter() - start) * 1000
                return True, rows, elapsed_ms
            except SQLAlchemyError as e:
                session.rollback()
                elapsed_ms = (time.perf_counter() - start) * 1000
                return False, self._format_error(e), elapsed_ms

    def search_clients_managers(self, name_like, shift_min, shift_max, has_manager):
        stmt = (
            select(
                Client.client_id,
                Client.name,
                Client.phone_num,
                Manager.manager_id,
                Manager.position,
                Manager.shift,
            )
            .outerjoin(Manager, Client.manager_id == Manager.manager_id)
            .where(Client.name.ilike(name_like))
        )
        if has_manager:
            stmt = stmt.where(Client.manager_id.is_not(None), Manager.shift.between(shift_min, shift_max))
        else:
            stmt = stmt.where(Client.manager_id.is_(None))
        stmt = stmt.order_by(Client.client_id).limit(30)
        return self._timed_orm(stmt)

    def search_bookings(self, date_from, date_to, seats_min, seats_max, section_like):
        stmt = (
            select(
                ClientTable.date,
                Client.name,
                Table.number,
                Table.num_of_seats,
                Table.section,
            )
            .join(Client, ClientTable.client_id == Client.client_id)
            .join(Table, ClientTable.table_id == Table.table_id)
            .where(
                ClientTable.date.between(date_from, date_to),
                Table.num_of_seats.between(seats_min, seats_max),
                Table.section.ilike(section_like),
            )
            .order_by(ClientTable.date.desc())
            .limit(30)
        )
        return self._timed_orm(stmt)

    def search_stats_by_manager(self, date_from, date_to, position_like, min_bookings):
        total_bookings = func.count().label("total_bookings")
        stmt = (
            select(
                Manager.manager_id,
                Manager.email,
                Manager.position,
                Table.section,
                total_bookings,
            )
            .join(Client, Client.manager_id == Manager.manager_id)
            .join(ClientTable, ClientTable.client_id == Client.client_id)
            .join(Table, ClientTable.table_id == Table.table_id)
            .where(
                ClientTable.date.between(date_from, date_to),
                Manager.position.ilike(position_like),
            )
            .group_by(Manager.manager_id, Manager.email, Manager.position, Table.section)
            .having(func.count() >= min_bookings)
            .order_by(total_bookings.desc())
        )
        return self._timed_orm(stmt)
