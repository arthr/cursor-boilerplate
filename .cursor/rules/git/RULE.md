---
description: "Always apply: padrões de Git"
alwaysApply: true
---

## Git
- Preferir Conventional Commits: `feat(scope): ...`, `fix(scope): ...`, `refactor(scope): ...`, `docs(scope): ...`.
- Mensagem curta e focada no porquê.
- Evitar comandos interativos quando possível (facilita automação).

## Conventional Commits - Referência rápida
- `feat(scope)`: Nova funcionalidade
- `fix(scope)`: Correção de bug
- `refactor(scope)`: Refatoração sem mudança de comportamento
- `docs(scope)`: Alterações em documentação
- `test(scope)`: Adição ou correção de testes
- `chore(scope)`: Tarefas de manutenção (build, configs, etc)
- `style(scope)`: Formatação, espaços em branco, etc
- `perf(scope)`: Melhorias de performance

## Customização
- Adapte os tipos de commit conforme convenção do time.
- Configure hooks de pre-commit se necessário (ex: lint-staged, commitlint).

