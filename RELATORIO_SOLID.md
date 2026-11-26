# 🧱 Princípios SOLID Aplicados no Trabalho 02 (S4_02)

Este relatório resume como os cinco princípios **SOLID** foram aplicados na refatoração do sistema de inventário e análise de risco.

---

## 1. SRP — Responsabilidade Única (*Single Responsibility Principle*)
* **Aplicação:** A classe `CalculadoraRisco` foi separada de `ServicoInventario`.
* **Benefício:** `CalculadoraRisco` trata exclusivamente da álgebra linear com NumPy (montagem de $M$, $v$, $A$, determinante, número de condição e resolução de $(I - A)x = b$), enquanto `ServicoInventario` coordena cadastros, validações de negócio e persistência.

## 2. OCP — Aberto/Fechado (*Open/Closed Principle*)
* **Aplicação:** O novo ativo `Firewall` (`fator_exposicao() -> 1.4`) foi adicionado ao domínio e ao `MAPA_TIPOS_EQUIPAMENTO` sem modificar uma única linha do motor de cálculo de risco.
* **Benefício:** O sistema permanece aberto para novos tipos de equipamentos e novas estratégias de ordenação (`EstrategiaOrdenacao`), mas fechado para alterações no núcleo matemático.

## 3. LSP — Substituição de Liskov (*Liskov Substitution Principle*)
* **Aplicação:** Todas as subclasses (`Computador`, `Notebook`, `Servidor`, `Switch`, `Firewall`) substituem `Equipamento` respeitando integralmente o contrato dos métodos `fator_exposicao()`, `to_dict()`, `__hash__()` e `__eq__()`.
* **Benefício:** A camada de serviços e a `CalculadoraRisco` operam sobre qualquer ativo de forma polimórfica, sem necessidade de verificações condicionais de classe.

## 4. ISP — Segregação de Interfaces (*Interface Segregation Principle*)
* **Aplicação:** As interfaces abstratas são enxutas e específicas — `InterfaceRepositorio` exige apenas `salvar()` e `carregar()`, e `EstrategiaOrdenacao` exige apenas `ordenar()`.
* **Benefício:** Implementações leves como `RepositorioMemoria` não ficam obrigadas a implementar métodos exclusivos de banco relacional (como `criar_indices()` ou consultas com `JOIN` do `RepositorioSQLite`).

## 5. DIP — Inversão de Dependência (*Dependency Inversion Principle*)
* **Aplicação:** Foi criada a abstração `InterfaceRepositorio` com implementações intercambiáveis (`RepositorioJSON`, `RepositorioMemoria` e `RepositorioSQLite`), injetadas no construtor de `ServicoInventario`.
* **Benefício:** As regras de negócio deixaram de depender diretamente do sistema de ficheiros JSON, permitindo alternar para SQLite ou memória isolada nos testes automatizados com `pytest`.