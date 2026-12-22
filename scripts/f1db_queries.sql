-- Queries behind the dashboard. Source: F1DB (https://github.com/f1db/f1db), PostgreSQL edition.

-- name: winners
SELECT r.year,
       d.last_name AS driver,
       c.name      AS team
FROM race r
JOIN race_data  x ON x.race_id = r.id AND x.type = 'RACE_RESULT' AND x.position_number = 1
JOIN driver      d ON d.id = x.driver_id
JOIN constructor c ON c.id = x.constructor_id
WHERE r.circuit_id = 'interlagos'
  AND r.year <= 2025
ORDER BY r.year;

-- name: turns
SELECT c.id AS circuit,
       c.turns
FROM race r
JOIN circuit c ON c.id = r.circuit_id
WHERE r.year = 2025
ORDER BY c.turns DESC, c.id DESC;
