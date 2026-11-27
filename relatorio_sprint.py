import json
import os
from servicos import ServicoInventario


def gerar_relatorio():
    print("==================================================")
    print("       RELATÓRIO DE VULNERABILIDADES - S4_07      ")
    print("==================================================\n")

    equipamentos = []
    vulnerabilidades = []

    if os.path.exists("equipamentos.json"):
        with open("equipamentos.json", "r", encoding="utf-8") as f:
            equipamentos = json.load(f)

    if os.path.exists("vulnerabilidades.json"):
        with open("vulnerabilidades.json", "r", encoding="utf-8") as f:
            vulnerabilidades = json.load(f)

    # Cria um dicionário de vulnerabilidades para consulta rápida por id_vul
    vuln_dict = {v.get("id_vul"): v for v in vulnerabilidades}

    print("--> 1. Total de Vulnerabilidades por Equipamento:")
    for eq in equipamentos:
        eq_nome = eq.get("nome", "Desconhecido")
        vuln_ids = eq.get("vulnerabilidades_ids", [])
        total_vulns = len(vuln_ids)
        print(f"  - Equipamento: {eq_nome} | Vulnerabilidades: {total_vulns}")

    print("\n--------------------------------------------------\n")

    print("--> 2. Vulnerabilidades por Faixa CVSS:")
    faixas = {"Baixa": 0, "Média": 0, "Alta": 0, "Crítica": 0}
    for v in vulnerabilidades:
        sev = float(v.get("severidade", 0))
        if sev < 4.0:
            faixas["Baixa"] += 1
        elif sev < 7.0:
            faixas["Média"] += 1
        elif sev < 9.0:
            faixas["Alta"] += 1
        else:
            faixas["Crítica"] += 1

    for faixa, qtd in faixas.items():
        print(f"  - {faixa}: {qtd}")

    print("\n--------------------------------------------------\n")

    # Calcula a soma CVSS por equipamento (reaproveitada nos itens 3, 4 e 5)
    ranking = []
    for eq in equipamentos:
        eq_id = eq.get("id_ativo")
        eq_nome = eq.get("nome", "Desconhecido")
        vuln_ids = eq.get("vulnerabilidades_ids", [])

        soma_cvss = 0.0
        for vid in vuln_ids:
            if vid in vuln_dict:
                soma_cvss += float(vuln_dict[vid].get("severidade", 0))

        ranking.append((eq_id, eq_nome, soma_cvss))

    # Busca o risco próprio calculado pelo motor NumPy para comparação
    analise = ServicoInventario().calcular_analise_risco_api()
    riscos_py = {
        item["id_ativo"]: item["risco_proprio"]
        for item in analise.get("equipamentos", [])
    }

    print("--> 3. Soma CVSS vs. Risco Próprio (Python/NumPy):")
    for eq_id, nome, soma in ranking:
        risco_py = riscos_py.get(eq_id, 0.0)
        print(f"  - {nome} | Soma CVSS: {soma:.2f} | Risco Próprio: {risco_py:.2f}")

    print("\n--------------------------------------------------\n")

    limite_cvss = 15.0
    print(f"--> 4. Equipamentos com Soma CVSS acima de {limite_cvss:.1f}:")
    acima_limite = [item for item in ranking if item[2] > limite_cvss]
    if not acima_limite:
        print("  - Nenhum equipamento acima do limite.")
    for _, nome, soma in acima_limite:
        print(f"  - {nome} - Soma CVSS: {soma:.2f}")

    print("\n--------------------------------------------------\n")

    print("--> 5. Relatório de Maior Risco (Soma CVSS por Equipamento):")
    ranking.sort(key=lambda x: x[2], reverse=True)

    for i, (_, nome, soma) in enumerate(ranking[:5], 1):
        print(f"  {i}. {nome} - Soma CVSS: {soma:.2f}")

    print("\n==================================================")


if __name__ == "__main__":
    gerar_relatorio()
