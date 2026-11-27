# 🛡️ Sistema de Inventário e Análise de Risco em Cibersegurança (Trabalho 02)

Sistema desenvolvido em **Python** aplicando **Programação Orientada a Objetos (POO)**, **Arquitetura em Camadas**, **Princípios SOLID**, **Padrões de Projeto**, **Persistência JSON/SQLite** e **Álgebra Linear (NumPy)** para gerenciar ativos de TI, catalogar vulnerabilidades e calcular a propagação de risco entre equipamentos interdependentes.

A aplicação pode ser consumida por **Painel Web**, **API RESTful (Flask)**, **Menu Interativo no Terminal (CLI)** e **Cliente HTTP independente**, estando totalmente empacotada em **Docker** e validada por **12 testes automatizados**.

---

## 🚀 Tecnologias Utilizadas
* **Python 3.11+**
* **Flask** — Servidor da API RESTful e entrega da Interface Web (`templates/index.html`)
* **NumPy** — Modelagem matricial, validação de invertibilidade e resolução do sistema linear
* **SQLite3** — Persistência relacional com chaves estrangeiras, `JOIN`s parametrizados, agregações e índices
* **Docker** — Containerização e portabilidade do ambiente (`Dockerfile` e `.dockerignore`)
* **Pytest & Unittest** — Suíte de 12 testes automatizados

---

## 📁 Estrutura do Projeto

```text
trabalho-02-cyber/
├── dominio/
│   └── __init__.py                 # Entidades puras, Polimorfismo (incl. Firewall), __hash__/__eq__ e Factory
├── persistencia/
│   └── __init__.py                 # InterfaceRepositorio, RepositorioJSON (atômico) e RepositorioMemoria
├── servicos/
│   └── __init__.py                 # ServicoInventario, CalculadoraRisco (NumPy) e Padrão Strategy
├── interface/
│   └── __init__.py                 # Menu interativo em linha de comando (CLI com suporte a Firewall)
├── templates/
│   └── index.html                  # Painel Web (Bootstrap + Fetch API com suporte a Firewall)
├── app.py                          # API RESTful Flask (delegação ao serviço, /health e /risco?ordenar=...)
├── trabalho_02.py                  # Ponto de entrada da CLI e fachada de importações do projeto
├── cliente_http.py                 # Cliente HTTP independente (urllib) para validação das rotas
├── consultas_sql.py                # RepositorioSQLite, JOINs parametrizados, índices e EXPLAIN QUERY PLAN
├── relatorio_sprint.py             # Relatório de agregações CVSS comparado ao motor NumPy (S4_07)
├── test_sistema.py                 # 12 testes automatizados (Unittest + Pytest)
├── schema_e_consultas.sql          # DDL das 4 tabelas relacionais, JOINs e índices (S4_06 / S4_08)
├── consultas_S4_07.sql             # 5 consultas SQL com GROUP BY, CASE, HAVING e LIMIT
├── equipamentos.json               # Base inicial de ativos em JSON (Servidor, Firewall e Notebook)
├── vulnerabilidades.json           # Catálogo inicial de vulnerabilidades (CVSS)
├── Dockerfile                      # Receita da imagem Docker (python:3.11-slim)
├── .dockerignore                   # Exclusões do contexto de build do Docker
├── .gitignore                      # Exclusões de versionamento do Git (.venv, caches, .db, temporários)
├── requirements.txt                # Dependências Python (flask, numpy)
├── RELATORIO_SOLID.md              # Relatório dos princípios SOLID (S4_02)
├── RELATORIO_DESIGN_PATTERNS.md    # Relatório de Padrões de Projeto e análise de Singleton (S4_03)
├── RELATORIO_CLIENTE_SERVIDOR.md   # Relatório de Arquitetura Cliente-Servidor e HTTP (S4_05)
└── RELATORIO_HASH_INDICES.md       # Relatório de Tabelas Hash, Índices e Benchmarks (S4_08)
```

---

## 🏛️ Arquitetura em Camadas (S4_01)

```mermaid
graph TD
    subgraph Interface ["Camada de Interface (Apresentação)"]
        API["app.py + templates/index.html (API REST Flask / Painel Web)"]
        CLI["interface/ (Menu Interativo CLI - SistemaInventario)"]
        HTTP["cliente_http.py (Cliente HTTP via urllib)"]
    end

    subgraph Servicos ["Camada de Serviços (Regras de Negócio)"]
        SRV["servicos/ (ServicoInventario + CalculadoraRisco + Strategy)"]
    end

    subgraph Dominio ["Camada de Domínio (Entidades Puras)"]
        DOM["dominio/ (Equipamento, Subclasses, Vulnerabilidade, FabricaEquipamento)"]
    end

    subgraph Persistencia ["Camada de Persistência (Dados)"]
        REP["persistencia/ (InterfaceRepositorio, RepositorioJSON, RepositorioMemoria)"]
        SQL["consultas_sql.py (RepositorioSQLite + Índices)"]
    end

    HTTP --> API
    API --> SRV
    CLI --> SRV
    SRV --> DOM
    SRV --> REP
    SRV --> SQL
    REP --> DOM
    SQL --> DOM
```

### Responsabilidade de Cada Camada
1. **`dominio/` (Camada de Domínio):**
   * Contém exclusivamente as entidades puras (`Equipamento`, subclasses polimórficas e `Vulnerabilidade`), sem qualquer dependência de Flask, JSON ou SQLite.
   * Implementa `FabricaEquipamento` (padrão *Factory*) para criação e reconstrução polimórfica de ativos, além de `__hash__` e `__eq__` baseados exclusivamente nos IDs imutáveis (`id_ativo` e `id_vul`).
2. **`servicos/` (Camada de Serviços):**
   * `ServicoInventario` centraliza validações e regras de negócio (bloqueio de ID duplicado, autodependência e soma de dependências $\ge 1.0$).
   * `CalculadoraRisco` isola o cálculo de Álgebra Linear com NumPy (SRP) e aplica o padrão *Strategy* para ordenação de resultados, aceitando tanto classes (`OrdenacaoPorRiscoEfetivo`, `OrdenacaoPorId`) quanto funções de primeira classe (`estrategia_ordenar_por_nome`, `estrategia_ordenar_por_risco_proprio`).
3. **`persistencia/` e `consultas_sql.py` (Camada de Persistência):**
   * Define a abstração enxuta `InterfaceRepositorio` (`salvar` e `carregar`), permitindo trocar a forma de armazenamento sem alterar as regras de negócio (DIP/ISP).
   * `RepositorioJSON` implementa escrita atômica (arquivo `.tmp` + `os.fsync` + `os.replace`) e recuperação segura diante de arquivos ausentes, vazios ou corrompidos.
   * `RepositorioMemoria` isola os testes automatizados do disco.
   * `RepositorioSQLite` persiste os dados em 4 tabelas relacionais com integridade referencial (`ON DELETE CASCADE`), consultas parametrizadas (`?`) e índices otimizados.
4. **`interface/`, `app.py`, `templates/` e `cliente_http.py` (Camada de Interface):**
   * Todas as interfaces (Web, API REST, CLI e Cliente HTTP) delegam validações e operações ao `ServicoInventario` e suportam integralmente os 5 tipos de ativos, incluindo `FIREWALLS`.

---

## 🧮 Modelo Matemático e Polimorfismo

Cada subclasse de `Equipamento` define polimorficamente seu **fator de exposição ao risco**:

| Classe       | Tipo (`tipo`)  | Fator de Exposição |
| :----------- | :------------- | :----------------: |
| `Computador` | `COMPUTADORES` |       `1.0`        |
| `Notebook`   | `NOTEBOOKS`    |       `1.2`        |
| `Switch`     | `SWITCHES`     |       `1.3`        |
| `Firewall`   | `FIREWALLS`    |       `1.4`        |
| `Servidor`   | `SERVIDORES`   |       `1.5`        |

### Equações do Sistema de Risco
1. **Risco Próprio ($b$):** Obtido pela matriz de incidência $M$ ($n \times m$, indicando quais vulnerabilidades afetam cada ativo) multiplicada pelo vetor de severidades CVSS $v$ ($m \times 1$), ponderado pelo fator de exposição $f_i$ de cada ativo:
   $$b_i = (M \cdot v)_i \times f_i$$
2. **Propagação de Risco ($x$):** As dependências entre equipamentos formam a matriz $A$ ($n \times n$), com diagonal principal nula ($A_{ii} = 0$) e soma de cada linha estritamente menor que $1$. Antes de resolver o sistema, o NumPy valida o **determinante** e o **número de condição** de $(I - A)$ e calcula:
   $$(I - A)x = b$$

---

## 🌐 Endpoints da API REST (`app.py`)

O servidor trata corpos inválidos com `request.get_json(silent=True)`, delega as regras ao `ServicoInventario` e retorna códigos HTTP semânticos em JSON (UTF-8):

| Método   | Rota                 | Descrição                                                                    | Status HTTP         |
| :------- | :------------------- | :--------------------------------------------------------------------------- | :------------------ |
| `GET`    | `/`                  | Renderiza o Painel Web (`templates/index.html`)                              | `200`               |
| `GET`    | `/health`            | Verifica disponibilidade do servidor e total de ativos carregados            | `200`               |
| `GET`    | `/equipamentos`      | Lista todos os equipamentos cadastrados                                      | `200`               |
| `GET`    | `/equipamentos/<id>` | Consulta um equipamento específico por ID                                    | `200`, `404`        |
| `POST`   | `/equipamentos`      | Cadastra um novo equipamento polimórfico                                     | `201`, `400`        |
| `PUT`    | `/equipamentos/<id>` | Atualiza dados de um equipamento preservando vulnerabilidades e dependências | `200`, `400`, `404` |
| `DELETE` | `/equipamentos/<id>` | Remove o equipamento e limpa dependências associadas em outros ativos        | `200`, `404`        |
| `GET`    | `/vulnerabilidades`  | Lista o catálogo de vulnerabilidades                                         | `200`               |
| `POST`   | `/vulnerabilidades`  | Cadastra e associa uma vulnerabilidade a um equipamento                      | `201`, `400`, `404` |
| `POST`   | `/dependencias`      | Registra propagação de risco entre ativos (Matriz $A$)                       | `201`, `400`, `404` |
| `GET`    | `/risco`             | Resolve $(I - A)x = b$ via NumPy. Aceita `?ordenar=risco\|id\|nome\|proprio` | `200`, `400`        |

---

## 🗄️ Persistência Relacional, Agregações e Índices (SQLite)

* **Esquema Relacional (`schema_e_consultas.sql`):** 4 tabelas (`equipamentos`, `vulnerabilidades`, tabela associativa N:N `equipamento_vulnerabilidade` equivalente à matriz $M$, e `dependencias_equipamentos` equivalente à matriz $A$).
* **Consultas Parametrizadas (`consultas_sql.py`):** Implementação segura contra SQL Injection com `INNER JOIN`, `LEFT JOIN` (vulnerabilidades órfãs) e `SELF JOIN` (dependências origem $\rightarrow$ destino).
* **Relatórios e Agregações (`consultas_S4_07.sql` e `relatorio_sprint.py`):** 5 consultas com `COUNT`, `SUM`, `CASE` (faixas CVSS), `GROUP BY`, `HAVING` e `LIMIT 5`, com validação cruzada entre o risco próprio calculado em SQL e pelo motor NumPy.
* **Otimização com Índices:** Criação de índices secundários (`idx_equipamentos_setor`, `idx_equipamentos_tipo` e `idx_vulnerabilidades_severidade`), validados via `EXPLAIN QUERY PLAN` demonstrando a mudança de varredura sequencial (`SCAN`, $O(n)$) para busca indexada (`SEARCH USING INDEX`, $O(\log n)$).

---

## 📚 Rastreabilidade das Entregas (Sprint 4)

| Sprint    | Tema                    | Principais Entregas / Documentação                                                                                               |
| :-------- | :---------------------- | :------------------------------------------------------------------------------------------------------------------------------- |
| **S4_01** | Arquitetura em Camadas  | Separação em `dominio/`, `persistencia/`, `servicos/` e `interface/`                                                             |
| **S4_02** | Princípios SOLID        | `CalculadoraRisco` (SRP), `Firewall` (OCP/LSP), `InterfaceRepositorio` (ISP/DIP) — [RELATORIO_SOLID.md](./RELATORIO_SOLID.md)    |
| **S4_03** | Design Patterns         | Factory, Repository e Strategy (classes e funções de 1ª classe) — [RELATORIO_DESIGN_PATTERNS.md](./RELATORIO_DESIGN_PATTERNS.md) |
| **S4_04** | Persistência JSON       | Escrita atômica (`.tmp` + `os.replace`) e tolerância a JSON vazio/corrompido em `persistencia/__init__.py`                       |
| **S4_05** | Cliente-Servidor e HTTP | Rota `/health`, `cliente_http.py` e contrato REST — [RELATORIO_CLIENTE_SERVIDOR.md](./RELATORIO_CLIENTE_SERVIDOR.md)             |
| **S4_06** | SQLite e JOINs          | 4 tabelas relacionais e consultas parametrizadas — [schema_e_consultas.sql](./schema_e_consultas.sql) e `consultas_sql.py`       |
| **S4_07** | Agregações SQL          | 5 consultas analíticas e relatório comparativo — [consultas_S4_07.sql](./consultas_S4_07.sql) e `relatorio_sprint.py`            |
| **S4_08** | Tabelas Hash e Índices  | `__hash__`/`__eq__`, índices SQLite e `EXPLAIN QUERY PLAN` — [RELATORIO_HASH_INDICES.md](./RELATORIO_HASH_INDICES.md)            |

---

## ▶️ Como Executar Localmente

### Pré-requisitos
* **Python 3.11+** instalado e disponível no terminal (`python --version`)
* **Git** para clonar o repositório
* **Docker Desktop** (opcional, necessário apenas para execução via container)

### 1. Clonar o repositório e entrar na pasta do projeto
```bash
git clone <URL_DO_REPOSITORIO>
cd <PASTA_DO_REPOSITORIO>
```

### 2. Criar ambiente virtual e instalar dependências
```bash
python -m venv .venv
```

Ative o ambiente virtual conforme o sistema operacional:
```powershell
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1
```
```bash
# Linux / macOS
source .venv/bin/activate
```

Instale as dependências do projeto e o `pytest`:
```bash
pip install -r requirements.txt pytest
```

### 3. Validar a aplicação com os testes automatizados
Antes de subir o servidor, rode a suíte completa para confirmar que todas as camadas estão funcionando:
```bash
python -m pytest -v
```

### 4. Iniciar a API REST e o Painel Web
```bash
python app.py
```

Com o servidor ativo na porta `5000`, acesse diretamente no navegador:
* **Painel Web:** `http://127.0.0.1:5000/`
* **Health Check:** `http://127.0.0.1:5000/health`
* **Listagem de Equipamentos:** `http://127.0.0.1:5000/equipamentos`
* **Análise de Risco (NumPy):** `http://127.0.0.1:5000/risco`
* **Análise de Risco ordenada (Strategy):**
  * `http://127.0.0.1:5000/risco?ordenar=risco` (maior risco efetivo)
  * `http://127.0.0.1:5000/risco?ordenar=nome` (ordem alfabética)
  * `http://127.0.0.1:5000/risco?ordenar=id` (ordem crescente de ID)
  * `http://127.0.0.1:5000/risco?ordenar=proprio` (maior risco próprio)

Para encerrar o servidor local, pressione `Ctrl + C` no terminal.

### 5. Executar os módulos e clientes auxiliares
Em um terminal na raiz do projeto (com o ambiente virtual ativado):
```bash
# Menu interativo em linha de comando (CLI)
python trabalho_02.py

# Cliente HTTP independente (requer a API Flask ou o container Docker em execução)
python cliente_http.py

# Relatório de agregações CVSS em SQLite comparado ao motor NumPy
python relatorio_sprint.py
```

---

## 🧪 Testes Automatizados

A suíte em `test_sistema.py` executa **12 testes** independentes de disco (usando `RepositorioMemoria` e `tmp_path`), validando:
* Polimorfismo (`Computador`, `Servidor` e `Firewall`);
* Rotas da API REST (`/equipamentos`, `/health`, `/risco?ordenar=risco`, códigos `200`, `400` e `404`);
* Invertibilidade e resolução matricial com NumPy;
* Princípios SOLID e Padrões Factory + Strategy;
* Persistência JSON atômica e tratamento de arquivo corrompido/vazio;
* Consultas SQLite com `INNER`/`LEFT`/`SELF JOIN`, as 5 agregações de `consultas_S4_07.sql` comparadas ao Python, uso de objetos como chave de dicionário (`__hash__`) e validação de índice com `EXPLAIN QUERY PLAN`.

```bash
python -m pytest -v
python -m unittest test_sistema.py -v
```

---

## 🐳 Como Executar com Docker

O projeto utiliza `Dockerfile` (`python:3.11-slim` com **Gunicorn**) e `.dockerignore` para construir uma imagem leve e isolada na porta `5000`. Com o **Docker Desktop** aberto e em execução:

```bash
# 1. Construir a imagem
docker build -t trabalho-02-cyber .

# 2. Iniciar o container em segundo plano
docker run -d --rm -p 5000:5000 --name api-inventario trabalho-02-cyber

# 3. Verificar se o container está ativo e acompanhar os logs
docker ps
docker logs api-inventario

# 4. Encerrar o container ao finalizar
docker stop api-inventario
```

Se preferir rodar em primeiro plano (encerrando com `Ctrl + C`):
```bash
docker run --rm -p 5000:5000 trabalho-02-cyber
```

Com o container ativo, a interface Web (`http://127.0.0.1:5000`) e todas as rotas da API ficam disponíveis para o navegador e para o `cliente_http.py`.