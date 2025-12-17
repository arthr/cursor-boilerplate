---
description: "Always apply: workflow de documentação e auditoria de consistência"
alwaysApply: true
---

## Princípio
- `docs/` é a documentação completa (adaptável para seu diretório principal de docs).
- `steering/` (se usado) é um conjunto curto e normativo que referencia `docs/`.

## Ao alterar docs
- Se mudar `docs/` ou `steering/`, considere regenerar apêndice de recência (se implementado):

```bash
python .cursor/rules/docs-workflow/scripts/update_fontes_recencia.py
```

- Se houver inconsistência entre `steering/` e `docs/`, corrija para ficar consistente (priorize `docs/`).

## Checagem rápida (steering)
- Sempre que houver mudanças que afetem regras de negócio, fluxo, arquitetura, stack, eventos ou estrutura, rode:

```bash
python .cursor/rules/docs-workflow/scripts/check_steering.py
```

## Scripts disponíveis
- **check_steering.py**: Valida links e consistência entre steering e docs
- **update_fontes_recencia.py**: Gera auditoria de recência de documentos baseado em Git

Ver `scripts/README.md` para documentação completa dos scripts.

## Customização
- Adapte os paths nos scripts para sua estrutura de diretórios.
- Configure variáveis de ambiente ou arquivos de config para personalizar comportamento.
- Ajuste a função `authority()` em `update_fontes_recencia.py` para suas categorias de documentos.

