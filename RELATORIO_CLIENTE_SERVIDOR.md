# 🌐 Arquitetura Cliente-Servidor e Comunicação HTTP (S4_05)

Este documento descreve a arquitetura cliente-servidor implementada no **Trabalho 02**, os endpoints REST expostos pelo servidor Flask, a semântica dos códigos HTTP e os clientes que consomem a API.

---

## 1. Papéis na Arquitetura Cliente-Servidor
* **Servidor (`app.py`):** Aplicação Flask em execução na porta `5000` com `host="0.0.0.0"`, permitindo conexões locais, via rede local ou através de container Docker. Recebe requisições HTTP, aciona a camada de serviços e devolve respostas serializadas em JSON (UTF-8).
* **Cliente Web (`templates/index.html`):** Interface gráfica no navegador que consome os endpoints da API via `fetch()` (`GET`, `POST`, `PUT`, `DELETE`) para gestão de ativos, vulnerabilidades, dependências e visualização da análise matricial.
* **Cliente HTTP em Linha de Comandos (`cliente_http.py`):** Script independente em Python (`urllib.request`) que envia requisições HTTP ao servidor, aceitando o endereço base por argumento, e inspeciona código de status, cabeçalho `Content-Type` e corpo JSON.

---

## 2. Endpoints Expostos pelo Servidor

| Método   | Rota                 | Descrição                                                                   | Códigos de Status                                 |
| :------- | :------------------- | :-------------------------------------------------------------------------- | :------------------------------------------------ |
| `GET`    | `/`                  | Entrega a página Web (`templates/index.html`).                              | `200 OK`                                          |
| `GET`    | `/health`            | Verifica disponibilidade do serviço e total de ativos carregados.           | `200 OK`                                          |
| `GET`    | `/equipamentos`      | Lista todos os equipamentos cadastrados.                                    | `200 OK`                                          |
| `GET`    | `/equipamentos/<id>` | Consulta um equipamento específico por ID.                                  | `200 OK`, `404 Not Found`                         |
| `POST`   | `/equipamentos`      | Regista um novo equipamento polimórfico.                                    | `201 Created`, `400 Bad Request`                  |
| `PUT`    | `/equipamentos/<id>` | Atualiza dados de um equipamento preservando vínculos existentes.           | `200 OK`, `400 Bad Request`, `404 Not Found`      |
| `DELETE` | `/equipamentos/<id>` | Remove um equipamento e limpa dependências associadas.                      | `200 OK`, `404 Not Found`                         |
| `GET`    | `/vulnerabilidades`  | Lista o catálogo de vulnerabilidades.                                       | `200 OK`                                          |
| `POST`   | `/vulnerabilidades`  | Cadastra e associa uma vulnerabilidade a um equipamento.                    | `201 Created`, `400 Bad Request`, `404 Not Found` |
| `POST`   | `/dependencias`      | Regista aresta de propagação de risco (Matriz $A$).                         | `201 Created`, `400 Bad Request`, `404 Not Found` |
| `GET`    | `/risco`             | Resolve $(I - A)x = b$ com NumPy e devolve determinante, condição e riscos. | `200 OK`, `400 Bad Request`                       |

---

## 3. Contrato HTTP e Tratamento de Erros
* **Formato de troca:** Requisições com corpo usam `Content-Type: application/json` e respostas usam `jsonify(...)` a partir dos métodos `to_dict()` das entidades de domínio.
* **Separação semântica de erros:**
  * `400 Bad Request` para dados ausentes, ID duplicado, autodependência ($A_{ii} \neq 0$), soma de linha $\ge 1$ ou matriz $(I - A)$ singular.
  * `404 Not Found` quando o equipamento informado não existe no inventário.
* **Empacotamento:** O `Dockerfile` expõe a porta `5000` e inicia `app.py` com `debug=False`, mantendo o servidor acessível fora do container com `docker run -p 5000:5000`.