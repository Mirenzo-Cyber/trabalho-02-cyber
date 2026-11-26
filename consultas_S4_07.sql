-- =====================================================================
-- TRABALHO 02 - SPRINT S4_07: CONSULTAS DE RELATÓRIO E AGREGAÇÕES
-- =====================================================================

-- 1. Contar quantas vulnerabilidades afetam cada equipamento.
SELECT
    e.id_ativo,
    e.nome AS equipamento_nome,
    COUNT(ev.id_vul) AS total_vulnerabilidades
FROM equipamentos e
LEFT JOIN equipamento_vulnerabilidade ev ON e.id_ativo = ev.id_ativo
GROUP BY e.id_ativo, e.nome
ORDER BY total_vulnerabilidades DESC, e.id_ativo ASC;

-- 2. Classificar as vulnerabilidades nas faixas do CVSS (Baixa, Média, Alta, Crítica).
SELECT
    CASE
        WHEN v.severidade < 4.0 THEN 'Baixa'
        WHEN v.severidade >= 4.0 AND v.severidade < 7.0 THEN 'Média'
        WHEN v.severidade >= 7.0 AND v.severidade < 9.0 THEN 'Alta'
        ELSE 'Crítica'
    END AS faixa_cvss,
    COUNT(v.id_vul) AS quantidade_vulnerabilidades
FROM vulnerabilidades v
GROUP BY faixa_cvss
ORDER BY quantidade_vulnerabilidades DESC;

-- 3. Calcular a soma das notas CVSS por equipamento e o risco próprio (soma * fator_exposicao) para comparar com o Python.
SELECT
    e.id_ativo,
    e.nome AS equipamento_nome,
    e.fator_exposicao,
    ROUND(COALESCE(SUM(v.severidade), 0.0), 2) AS soma_cvss,
    ROUND(COALESCE(SUM(v.severidade), 0.0) * e.fator_exposicao, 2) AS risco_proprio_sql
FROM equipamentos e
LEFT JOIN equipamento_vulnerabilidade ev ON e.id_ativo = ev.id_ativo
LEFT JOIN vulnerabilidades v ON ev.id_vul = v.id_vul
GROUP BY e.id_ativo, e.nome, e.fator_exposicao
ORDER BY e.id_ativo ASC;

-- 4. Listar apenas os equipamentos com soma CVSS acima de um limite
SELECT
    e.id_ativo,
    e.nome AS equipamento_nome,
    ROUND(SUM(v.severidade), 2) AS soma_cvss
FROM equipamentos e
INNER JOIN equipamento_vulnerabilidade ev ON e.id_ativo = ev.id_ativo
INNER JOIN vulnerabilidades v ON ev.id_vul = v.id_vul
GROUP BY e.id_ativo, e.nome
HAVING SUM(v.severidade) > 15.0
ORDER BY soma_cvss DESC;

-- 5. Gerar um relatório com os cinco equipamentos de maior soma CVSS.
SELECT
    e.id_ativo,
    e.nome AS equipamento_nome,
    ROUND(COALESCE(SUM(v.severidade), 0.0), 2) AS soma_cvss
FROM equipamentos e
LEFT JOIN equipamento_vulnerabilidade ev ON e.id_ativo = ev.id_ativo
LEFT JOIN vulnerabilidades v ON ev.id_vul = v.id_vul
GROUP BY e.id_ativo, e.nome
ORDER BY soma_cvss DESC, e.id_ativo ASC
LIMIT 5;