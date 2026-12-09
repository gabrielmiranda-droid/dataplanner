-- SQL de demonstração: todas as consultas operam na base tratada.
-- Indicadores da rede
SELECT COUNT(*) AS reservas, SUM(cancelamento) AS canceladas,
 ROUND(100.0*AVG(cancelamento),2) AS taxa_cancelamento,
 SUM(CASE WHEN status_reserva='Concluída' THEN receita_total_rs END) AS receita_concluidas
FROM vw_reservas;
-- JOIN explícito: receita por unidade
SELECT h.hotel, COUNT(*) AS reservas_concluidas, ROUND(SUM(r.receita_total_rs),2) AS receita
FROM reservas r JOIN hoteis h ON h.hotel_id=r.hotel_id
WHERE r.status_reserva='Concluída' GROUP BY h.hotel ORDER BY receita DESC;
-- Canais (inclui ausentes com rótulo, não os descarta)
SELECT COALESCE(canal_reserva,'Não informado') canal, COUNT(*) reservas,
 SUM(cancelamento) canceladas, ROUND(100.0*AVG(cancelamento),2) taxa
FROM vw_reservas GROUP BY canal ORDER BY reservas DESC;
-- Série mensal de reservas registradas
SELECT substr(data_reserva,1,7) mes,COUNT(*) reservas FROM reservas GROUP BY mes ORDER BY mes;
-- Plano de execução e indexação
EXPLAIN QUERY PLAN SELECT * FROM reservas WHERE data_reserva BETWEEN '2026-01-01' AND '2026-01-31';
PRAGMA foreign_key_check;
PRAGMA integrity_check;
