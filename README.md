# 🛡️ API de Inventário e Análise de Risco (Trabalho 02)

Sistema desenvolvido em Python utilizando Programação Orientada a Objetos (POO), Arquitetura em Camadas, Persistência JSON/SQLite e Álgebra Linear para gerenciar inventários de ativos de cibersegurança. O sistema calcula o risco efetivo de vulnerabilidades através da resolução do sistema linear $(I - A)x = b$, sendo disponibilizado via CLI, API RESTful com Flask e container Docker.

## 🚀 Tecnologias Utilizadas
* **Python 3.11+**
* **Flask** (API RESTful e Interface Web)
* **NumPy** (Cálculo matricial e validação de invertibilidade)
* **SQLite3** (Persistência relacional, JOINs parametrizados, agregações e índices)
* **Docker** (Containerização)
* **Pytest & Unittest** (Testes automatizados)

---

## 🏛️ Arquitetura de Software e Separação em Camadas (S4_01)

```mermaid
graph TD
    subgraph Interface ["Camada de Interface (Apresentação)"]
        API["app.py + templates/index.html (API REST Flask / Web)"]
        CLI["interface/ (Menu Interativo CLI - SistemaInventario)"]
        HTTP["cliente_http.py (Cliente HTTP via urllib)"]
    end

    subgraph Servicos ["Camada de Serviços (Regras de Negócio)"]
        SRV["servicos/ (ServicoInventario + CalculadoraRisco + Strategy)"]
    end

    subgraph Dominio ["Camada de Domínio (Entidades Puras)"]
        DOM["dominio/ (Equipamento, Computador, Notebook, Servidor, Switch, Firewall, Vulnerabilidade, FabricaEquipamento)"]
    end

    subgraph Persistencia ["Camada de Persistência (Dados)"]
        REP["persistencia/ (RepositorioJSON, RepositorioMemoria)"]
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