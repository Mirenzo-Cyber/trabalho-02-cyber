# Importa as ferramentas de teste padrão do Python e o Pytest
import sqlite3
import unittest
import pytest

# Importa as classes que criamos no arquivo trabalho_02.py
from trabalho_02 import Computador, Servidor

# Importa a nossa API Flask do arquivo app.py
from app import app


# =====================================================================
# PARTE 1: TESTES DE ORIENTAÇÃO A OBJETOS (Usando Unittest)
# =====================================================================
class TestEquipamentos(unittest.TestCase):

    def test_fator_exposicao_computador(self):
        # 1. Cria um computador de teste
        pc = Computador(10, "PC Admin", "Matheus", "TI", "COMPUTADORES")

        # 2. Verifica se o fator de exposição dele é 1.0
        self.assertEqual(pc.fator_exposicao(), 1.0)

    def test_fator_exposicao_servidor_polimorfismo(self):
        # 1. Cria um servidor de teste
        servidor = Servidor(11, "Servidor Web", "Matheus", "TI", "SERVIDORES")

        # 2. Verifica se o polimorfismo funcionou e o fator mudou para 1.5
        self.assertEqual(servidor.fator_exposicao(), 1.5)


# =====================================================================
# PARTE 2: TESTES DA API E MATRIZES NUMPY (Usando Pytest)
# =====================================================================


# Cria um "cliente virtual" para testar a API sem precisar ligar o Docker
@pytest.fixture
def cliente_api():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_api_rota_listar_equipamentos(cliente_api):
    # 1. Simula um acesso à rota de listar equipamentos (GET)
    resposta = cliente_api.get("/equipamentos")

    # 2. Verifica se a API respondeu com sucesso (código 200)
    assert resposta.status_code == 200


def test_api_validacao_e_ordenacao_risco(cliente_api):
    # Valida retornos de erro 404/400 e ordenação por Strategy via query string
    assert cliente_api.get("/equipamentos/999999").status_code == 404
    assert cliente_api.post("/equipamentos", json={}).status_code == 400
    assert cliente_api.get("/risco?ordenar=risco").status_code == 200


def test_calculo_risco_numpy():
    from persistencia import RepositorioMemoria
    from servicos import ServicoInventario

    # 1. Inicia o sistema em memória (independente dos arquivos .json em disco)
    sistema = ServicoInventario(repositorio=RepositorioMemoria())
    sistema.registrar_equipamento(1, "Servidor Core", "TI", "Data Center", "SERVIDORES")
    sistema.registrar_equipamento(2, "Firewall Borda", "TI", "Rede", "FIREWALLS")
    sistema.associar_vulnerabilidade(101, 1, "Falha SSH", "Acesso", 8.0)
    sistema.associar_vulnerabilidade(102, 2, "CVE Rede", "Rede", 5.0)
    sistema.registrar_dependencia(1, 2, 0.3)

    # 2. Roda a função que faz o cálculo matricial
    resultado = sistema.calcular_analise_risco_api()

    # 3. Verifica se a matriz (I - A) é invertível matematicamente
    assert resultado["invertivel"] is True

    # 4. Verifica se o determinante é diferente de zero
    assert resultado["determinante"] != 0


def test_solid():
    from dominio import Firewall, Equipamento
    from persistencia import RepositorioMemoria
    from servicos import ServicoInventario

    s = ServicoInventario(repositorio=RepositorioMemoria())
    fw = s.registrar_equipamento(99, "FW", "TI", "Rede", "FIREWALLS")
    assert (
        isinstance(fw, Equipamento)
        and isinstance(fw, Firewall)
        and fw.fator_exposicao() == 1.4
    )
    s.associar_vulnerabilidade(1, 99, "CVE", "Rede", 5.0)
    assert s.calcular_analise_risco_api()["equipamentos"][0]["risco_proprio"] == 7.0


def test_design_patterns_s4_03():
    from dominio import FabricaEquipamento, Servidor
    from persistencia import RepositorioMemoria
    from servicos import (
        ServicoInventario,
        OrdenacaoPorRiscoEfetivo,
        estrategia_ordenar_por_nome,
    )

    eq = FabricaEquipamento.de_dicionario(
        {
            "id_ativo": 10,
            "nome": "Z-Server",
            "responsavel": "TI",
            "setor": "Core",
            "tipo": "SERVIDORES",
        }
    )
    assert isinstance(eq, Servidor) and eq.fator_exposicao() == 1.5
    s = ServicoInventario(repositorio=RepositorioMemoria())
    s.registrar_equipamento(1, "B-Ativo", "TI", "Rede", "COMPUTADORES")
    s.registrar_equipamento(2, "A-Ativo", "TI", "Rede", "SERVIDORES")
    s.associar_vulnerabilidade(1, 1, "V1", "Geral", 2.0)
    s.associar_vulnerabilidade(2, 2, "V2", "Geral", 8.0)
    rel_risco = s.calcular_analise_risco_api(
        estrategia_ordenacao=OrdenacaoPorRiscoEfetivo()
    )
    assert rel_risco["equipamentos"][0]["id_ativo"] == 2
    rel_nome = s.calcular_analise_risco_api(
        estrategia_ordenacao=estrategia_ordenar_por_nome
    )
    assert rel_nome["equipamentos"][0]["nome"] == "A-Ativo"


def test_persistencia_json_s4_04(tmp_path):
    from dominio import Servidor, Firewall
    from persistencia import RepositorioJSON
    from servicos import ServicoInventario

    arq_eq = str(tmp_path / "eq_teste.json")
    arq_vul = str(tmp_path / "vul_teste.json")
    repo = RepositorioJSON(arq_eq=arq_eq, arq_vul=arq_vul)

    # 1. Testa gravação atômica e recarga preservando subclasses, acentuação e vínculos
    s1 = ServicoInventario(repositorio=repo)
    s1.registrar_equipamento(10, "Servidor de Aplicação", "João", "TI", "SERVIDORES")
    s1.registrar_equipamento(
        20, "Firewall de Perímetro", "Maria", "Segurança", "FIREWALLS"
    )
    s1.associar_vulnerabilidade(500, 10, "Injeção de Comando", "Validação", 9.0)
    s1.registrar_dependencia(10, 20, 0.4)

    s2 = ServicoInventario(repositorio=repo)
    assert isinstance(s2.equipamentos[10], Servidor)
    assert isinstance(s2.equipamentos[20], Firewall)
    assert s2.equipamentos[10].vulnerabilidades_ids == [500]
    assert s2.equipamentos[10].dependencias == {"20": 0.4}
    assert s2.vulnerabilidades[500].descricao == "Injeção de Comando"

    # 2. Testa tratamento de arquivo corrompido ou vazio sem quebrar o sistema
    with open(arq_eq, "w", encoding="utf-8") as f:
        f.write("{json_corrompido_invalido")
    with open(arq_vul, "w", encoding="utf-8") as f:
        f.write("")
    eq_lidos, vul_lidos = repo.carregar()
    assert eq_lidos == {} and vul_lidos == {}


def test_health_s4_05(cliente_api):
    resp = cliente_api.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "online"


def test_sql_joins_parametrizados_s4_06(tmp_path):
    from dominio import Vulnerabilidade
    from consultas_sql import RepositorioSQLite
    from servicos import ServicoInventario

    banco_teste = str(tmp_path / "teste_s4_06.db")
    repo_sql = RepositorioSQLite(caminho_banco=banco_teste)
    servico = ServicoInventario(repositorio=repo_sql)

    servico.registrar_equipamento(1, "Servidor SQL", "DBA", "TI", "SERVIDORES")
    servico.registrar_equipamento(2, "Switch Core", "Redes", "Infra", "SWITCHES")
    servico.associar_vulnerabilidade(10, 1, "SQL Injection", "Web", 9.8)
    servico.vulnerabilidades[20] = Vulnerabilidade(
        20, "Porta Telnet Aberta", "Rede", 5.0
    )
    servico.registrar_dependencia(1, 2, 0.35)

    afetados = repo_sql.listar_vulnerabilidades_com_equipamentos(severidade_minima=8.0)
    assert len(afetados) == 1 and afetados[0]["id_vul"] == 10

    orfas = repo_sql.listar_vulnerabilidades_sem_equipamento(status_filtro="Aberta")
    assert len(orfas) == 1 and orfas[0]["id_vul"] == 20

    deps = repo_sql.listar_dependencias_autojuncao(peso_minimo=0.1)
    assert (
        len(deps) == 1
        and deps[0]["nome_origem"] == "Servidor SQL"
        and deps[0]["nome_destino"] == "Switch Core"
    )


def test_agregacoes_sql_s4_07(tmp_path):
    from consultas_sql import RepositorioSQLite
    from servicos import ServicoInventario

    banco = str(tmp_path / "teste_s4_07.db")
    repo = RepositorioSQLite(caminho_banco=banco)
    servico = ServicoInventario(repositorio=repo)

    servico.registrar_equipamento(1, "Servidor Prod", "TI", "DC", "SERVIDORES")
    servico.registrar_equipamento(2, "Firewall", "TI", "Rede", "FIREWALLS")
    servico.associar_vulnerabilidade(101, 1, "SSH Fraco", "Acesso", 8.5)
    servico.associar_vulnerabilidade(102, 1, "RCE Lib", "Software", 9.2)
    servico.associar_vulnerabilidade(101, 2, "SSH Fraco", "Acesso", 8.5)

    with open("consultas_S4_07.sql", "r", encoding="utf-8") as f:
        consultas = [q.strip() for q in f.read().split(";") if q.strip()]

    conn = sqlite3.connect(banco)
    try:
        resultados = [conn.execute(q).fetchall() for q in consultas]
    finally:
        conn.close()

    # 1. Contagem por equipamento | 3. Risco próprio SQL == Python | 4. HAVING > 15.0 | 5. Top 5
    assert resultados[0][0] == (1, "Servidor Prod", 2)
    analise_py = servico.calcular_analise_risco_api()
    mapa_py = {
        item["id_ativo"]: item["risco_proprio"] for item in analise_py["equipamentos"]
    }
    for id_ativo, _, _, _, risco_sql in resultados[2]:
        assert abs(risco_sql - mapa_py[id_ativo]) < 0.01
    assert len(resultados[3]) == 1 and resultados[3][0][0] == 1
    assert resultados[4][0][0] == 1


def test_hash_e_indices_s4_08(tmp_path):
    from dominio import Servidor, Computador
    from consultas_sql import RepositorioSQLite

    # 1. Testa uso de Equipamento como chave de dicionário (Item 4)
    srv1 = Servidor(1, "Srv-A", "TI", "Data Center", "SERVIDORES")
    srv1_copia = Computador(1, "Srv-A-Renomeado", "Outro", "Outro", "COMPUTADORES")
    mapa_alocacao = {srv1: "Rack Principal 01"}
    assert mapa_alocacao[srv1_copia] == "Rack Principal 01"

    # 2. Testa criação de índice e comparação com EXPLAIN QUERY PLAN (Item 5)
    banco = str(tmp_path / "teste_indices.db")
    repo = RepositorioSQLite(caminho_banco=banco)
    repo.salvar({1: srv1}, {})
    planos = repo.comparar_plano_execucao_indice("Data Center")
    assert "SCAN" in planos["antes_sem_indice"].upper()
    assert "SEARCH" in planos["depois_com_indice"].upper()
    assert "IDX_EQUIPAMENTOS_SETOR" in planos["depois_com_indice"].upper()
