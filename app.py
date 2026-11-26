# Importa as ferramentas do Flask para criar a API e carregar a página HTML
from flask import Flask, jsonify, request, render_template

# Importa as classes e estratégias do nosso sistema principal
from trabalho_02 import (
    SistemaInventario,
    OrdenacaoPorRiscoEfetivo,
    OrdenacaoPorId,
    estrategia_ordenar_por_nome,
    estrategia_ordenar_por_risco_proprio,
)

# Cria a aplicação Flask
app = Flask(__name__)

# Inicia o sistema e carrega os dados dos arquivos JSON para a memória
sistema = SistemaInventario()

# Mapeamento das estratégias de ordenação (S4_03)
ESTRATEGIAS_ORDENACAO = {
    "risco": OrdenacaoPorRiscoEfetivo(),
    "id": OrdenacaoPorId(),
    "nome": estrategia_ordenar_por_nome,
    "proprio": estrategia_ordenar_por_risco_proprio,
}


# --- ROTA RAIZ: Abre a Interface Web no navegador ---
@app.route("/", methods=["GET"])
def rota_inicial():
    # Carrega o arquivo index.html que está dentro da pasta templates
    return render_template("index.html")


# --- ROTA 1: Listar todos os Equipamentos (GET) ---
@app.route("/equipamentos", methods=["GET"])
def obter_equipamentos():
    # Transforma todos os objetos de equipamentos da memória em dicionários
    lista_equipamentos = [eq.to_dict() for eq in sistema.equipamentos.values()]
    return jsonify(lista_equipamentos), 200


# --- ROTA EXTRA: Buscar um único Equipamento pelo ID (GET) ---
@app.route("/equipamentos/<int:id_ativo>", methods=["GET"])
def obter_equipamento_por_id(id_ativo):
    if id_ativo not in sistema.equipamentos:
        return jsonify({"erro": "Equipamento não encontrado."}), 404
    return jsonify(sistema.equipamentos[id_ativo].to_dict()), 200


# --- ROTA 2: Cadastrar Novo Equipamento (POST) ---
@app.route("/equipamentos", methods=["POST"])
def criar_equipamento():
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict) or "id_ativo" not in dados:
        return jsonify({"erro": "Dados incompletos. Informe o id_ativo."}), 400

    nome = dados.get("nome")
    responsavel = dados.get("responsavel")
    setor = dados.get("setor")
    tipo = dados.get("tipo")

    if not all([nome, responsavel, setor, tipo]):
        return jsonify({"erro": "Informe nome, responsavel, setor e tipo."}), 400

    try:
        novo_eq = sistema.registrar_equipamento(
            dados["id_ativo"], nome, responsavel, setor, tipo
        )
    except (ValueError, TypeError) as e:
        return jsonify({"erro": str(e)}), 400

    return (
        jsonify(
            {
                "mensagem": f"Equipamento '{novo_eq.nome}' cadastrado com sucesso!",
                "equipamento": novo_eq.to_dict(),
            }
        ),
        201,
    )


# --- ROTA 3: Atualizar Equipamento Existente (PUT) ---
@app.route("/equipamentos/<int:id_ativo>", methods=["PUT"])
def atualizar_equipamento(id_ativo):
    if id_ativo not in sistema.equipamentos:
        return jsonify({"erro": "Equipamento não encontrado para atualização."}), 404

    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify({"erro": "Corpo JSON inválido."}), 400

    eq_atual = sistema.equipamentos[id_ativo]

    novo_nome = dados.get("nome", eq_atual.nome)
    novo_resp = dados.get("responsavel", eq_atual.responsavel)
    novo_setor = dados.get("setor", eq_atual.setor)
    novo_tipo = dados.get("tipo", eq_atual.tipo)

    eq_atualizado = sistema.criar_objeto_equipamento(
        id_ativo, novo_nome, novo_resp, novo_setor, novo_tipo
    )

    # Mantém as vulnerabilidades e dependências que o equipamento já tinha
    eq_atualizado.vulnerabilidades_ids = eq_atual.vulnerabilidades_ids
    eq_atualizado.dependencias = eq_atual.dependencias

    sistema.equipamentos[id_ativo] = eq_atualizado
    sistema.salvar_dados()

    return (
        jsonify(
            {
                "mensagem": f"Equipamento {id_ativo} atualizado com sucesso!",
                "equipamento": eq_atualizado.to_dict(),
            }
        ),
        200,
    )


# --- ROTA 4: Apagar Equipamento (DELETE) ---
@app.route("/equipamentos/<int:id_ativo>", methods=["DELETE"])
def deletar_equipamento(id_ativo):
    if id_ativo not in sistema.equipamentos:
        return jsonify({"erro": "Equipamento não encontrado para exclusão."}), 404

    removido = sistema.equipamentos.pop(id_ativo)

    # Remove também qualquer dependência que outros ativos tinham com este ID
    for eq in sistema.equipamentos.values():
        if str(id_ativo) in eq.dependencias:
            del eq.dependencias[str(id_ativo)]

    sistema.salvar_dados()

    return (
        jsonify(
            {
                "mensagem": f"Equipamento '{removido.nome}' (ID {id_ativo}) removido com sucesso!"
            }
        ),
        200,
    )


# --- ROTA 5: Listar Vulnerabilidades (GET) ---
@app.route("/vulnerabilidades", methods=["GET"])
def obter_vulnerabilidades():
    lista_vul = [vul.to_dict() for vul in sistema.vulnerabilidades.values()]
    return jsonify(lista_vul), 200


# --- ROTA 6: Cadastrar e Associar Vulnerabilidade (POST) ---
@app.route("/vulnerabilidades", methods=["POST"])
def criar_vulnerabilidade():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict) or "id_vul" not in dados or "id_ativo" not in dados:
        return (
            jsonify({"erro": "Informe o ID da vulnerabilidade e o ID do equipamento."}),
            400,
        )

    try:
        sistema.associar_vulnerabilidade(
            dados["id_vul"],
            dados["id_ativo"],
            dados.get("descricao", "Sem descrição"),
            dados.get("categoria", "Geral"),
            dados.get("severidade", 1.0),
        )
    except LookupError as e:
        return jsonify({"erro": str(e)}), 404
    except (ValueError, TypeError) as e:
        return jsonify({"erro": str(e)}), 400

    return (
        jsonify({"mensagem": "Vulnerabilidade registrada e associada com sucesso!"}),
        201,
    )


# --- ROTA 7: Cadastrar Dependência entre Equipamentos (POST) ---
@app.route("/dependencias", methods=["POST"])
def criar_dependencia():
    dados = request.get_json(silent=True)
    if (
        not isinstance(dados, dict)
        or "id_origem" not in dados
        or "id_destino" not in dados
        or "peso" not in dados
    ):
        return jsonify({"erro": "Dados de dependência incompletos."}), 400

    try:
        sistema.registrar_dependencia(
            dados["id_origem"], dados["id_destino"], dados["peso"]
        )
    except LookupError as e:
        return jsonify({"erro": str(e)}), 404
    except (ValueError, TypeError) as e:
        return jsonify({"erro": str(e)}), 400

    return jsonify({"mensagem": "Dependência registrada com sucesso!"}), 201


# --- ROTA 8: Calcular Risco Total com NumPy (GET) ---
@app.route("/risco", methods=["GET"])
def relatorio_risco():
    chave_ordem = request.args.get("ordenar", "").lower()
    estrategia = ESTRATEGIAS_ORDENACAO.get(chave_ordem)
    resultados = sistema.calcular_analise_risco_api(estrategia_ordenacao=estrategia)

    if isinstance(resultados, dict) and "erro" in resultados:
        return jsonify(resultados), 400

    return jsonify(resultados), 200


@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({"status": "online", "total_ativos": len(sistema.equipamentos)}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
