ANALYZE public."Client";
ANALYZE public."Client_Table";
ANALYZE public."Table";

EXPLAIN (ANALYZE, BUFFERS)
SELECT client_id, name, phone_num
FROM public."Client"
WHERE phone_num = (SELECT phone_num FROM public."Client" LIMIT 1);

EXPLAIN (ANALYZE, BUFFERS)
SELECT c.name, c.phone_num, ct.date, t."number", t.section
FROM public."Client" c
JOIN public."Client_Table" ct ON ct."Client_client_id" = c.client_id
JOIN public."Table" t ON t.table_id = ct."Table_table_id"
WHERE c.phone_num = (SELECT phone_num FROM public."Client" LIMIT 1)
ORDER BY ct.date DESC;

EXPLAIN (ANALYZE, BUFFERS)
SELECT client_id, name, phone_num
FROM public."Client"
WHERE to_tsvector('simple', name) @@ to_tsquery('simple', 'Олександр & Коваленко')
ORDER BY client_id
LIMIT 50;

EXPLAIN (ANALYZE, BUFFERS)
SELECT t.section, COUNT(*) AS total_bookings
FROM public."Client" c
JOIN public."Client_Table" ct ON ct."Client_client_id" = c.client_id
JOIN public."Table" t ON t.table_id = ct."Table_table_id"
WHERE to_tsvector('simple', c.name) @@ to_tsquery('simple', 'Анна & Шевченко')
GROUP BY t.section
ORDER BY total_bookings DESC;

EXPLAIN (ANALYZE, BUFFERS)
SELECT client_id, name, phone_num
FROM public."Client"
WHERE phone_num BETWEEN 550000000 AND 750000000
ORDER BY phone_num
LIMIT 50;

CREATE INDEX IF NOT EXISTS idx_client_phone_hash
ON public."Client" USING hash (phone_num);

CREATE INDEX IF NOT EXISTS idx_client_name_gin
ON public."Client" USING gin (to_tsvector('simple', name));

ANALYZE public."Client";

SELECT t.section, COUNT(*) AS total_bookings
FROM public."Client" c
JOIN public."Client_Table" ct ON ct."Client_client_id" = c.client_id
JOIN public."Table" t ON t.table_id = ct."Table_table_id"
WHERE to_tsvector('simple', c.name) @@ to_tsquery('simple', 'Анна & Шевченко')
GROUP BY t.section
ORDER BY total_bookings DESC;
