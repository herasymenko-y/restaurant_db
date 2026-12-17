CREATE TABLE IF NOT EXISTS public.manager_trigger_log (
    log_id SERIAL PRIMARY KEY,
    operation VARCHAR(10) NOT NULL,
    manager_id INTEGER,
    details TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE OR REPLACE FUNCTION public.trg_manager_check_fn()
RETURNS TRIGGER AS $$
DECLARE
    v_client_id INTEGER;
    v_client_count INTEGER := 0;
    cur_clients CURSOR (p_mgr_id INTEGER) FOR
        SELECT client_id FROM public."Client" WHERE manager_id = p_mgr_id;
BEGIN
    IF TG_OP = 'UPDATE' THEN
        NEW.email := lower(trim(NEW.email));
        NEW.position := trim(NEW.position);

        IF NEW.shift < 1 OR NEW.shift > 3 OR position('@' IN NEW.email) = 0 THEN
            RAISE EXCEPTION 'Некоректні дані менеджера %: shift=%, email=%', NEW.manager_id, NEW.shift, NEW.email;
        END IF;

        INSERT INTO public.manager_trigger_log (operation, manager_id, details)
        VALUES (TG_OP, NEW.manager_id, 'Оновлено менеджера: ' || OLD.email || ' -> ' || NEW.email);
        RETURN NEW;

    ELSIF TG_OP = 'DELETE' THEN
        OPEN cur_clients(OLD.manager_id);
        LOOP
            FETCH cur_clients INTO v_client_id;
            EXIT WHEN NOT FOUND;
            v_client_count := v_client_count + 1;
        END LOOP;
        CLOSE cur_clients;

        IF v_client_count > 0 THEN
            RAISE EXCEPTION 'Заборонено видалення менеджера %: закріплено клієнтів (%)', OLD.manager_id, v_client_count;
        END IF;

        INSERT INTO public.manager_trigger_log (operation, manager_id, details)
        VALUES (TG_OP, OLD.manager_id, 'Видалено менеджера без клієнтів: ' || OLD.email);
        RETURN OLD;
    END IF;

    RETURN NULL;
EXCEPTION
    WHEN OTHERS THEN
        INSERT INTO public.manager_trigger_log (operation, manager_id, details)
        VALUES (TG_OP, OLD.manager_id, 'ПОМИЛКА: ' || SQLERRM);
        RAISE NOTICE 'Тригер скасував операцію %: %', TG_OP, SQLERRM;
        RETURN NULL;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_manager_before_upd_del ON public."Manager";

CREATE TRIGGER trg_manager_before_upd_del
BEFORE UPDATE OR DELETE ON public."Manager"
FOR EACH ROW
EXECUTE FUNCTION public.trg_manager_check_fn();

INSERT INTO public."Manager" (manager_id, email, shift, "position")
VALUES (999001, 'Test.Mgr@Rest.UA', 1, 'Адміністратор'),
       (999002, 'free.mgr@rest.ua', 2, 'Хостес')
ON CONFLICT (manager_id) DO NOTHING;

INSERT INTO public."Client" (client_id, name, phone_num, manager_id)
VALUES (999001, 'Тестовий Клієнт', 671112233, 999001)
ON CONFLICT (client_id) DO NOTHING;

UPDATE public."Manager"
SET email = '  NEW.Email@Rest.UA  ', "position" = '  Керуючий  '
WHERE manager_id = 999001;

UPDATE public."Manager"
SET shift = 9
WHERE manager_id = 999001;

DELETE FROM public."Manager"
WHERE manager_id = 999001;

DELETE FROM public."Manager"
WHERE manager_id = 999002;

SELECT * FROM public."Manager" WHERE manager_id IN (999001, 999002);
SELECT * FROM public.manager_trigger_log ORDER BY log_id DESC LIMIT 10;
