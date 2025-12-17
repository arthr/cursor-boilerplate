# Cursor Rules Boilerplate

Sistema modular de regras e configurações para Cursor AI, projetado para projetos Solo Dev com foco em produtividade, consistência e rastreabilidade.

## Overview

Este boilerplate fornece:
- **Sistema de regras modular** para Cursor AI (.cursor/rules/)
- **Fluxo de trabalho estruturado** (task planning → execution → review)
- **Scripts Python auxiliares** para auditoria de documentação
- **Exemplos de code style** para múltiplas stacks
- **Templates de Spec-driven development** (EARS requirements)
- **Estruturas de projeto** de referência

## Quick Start

### 1. Copiar para seu projeto

```bash
# Opção A: Copiar manualmente
cp -r cursor_boilerplate/.cursor /seu-projeto/.cursor
cp cursor_boilerplate/.cursor/mcp.json.example /seu-projeto/.cursor/mcp.json

# Opção B: Git
cd /seu-projeto
git clone https://github.com/seu-usuario/cursor-boilerplate.git temp
cp -r temp/cursor_boilerplate/.cursor .
rm -rf temp
```

### 2. Customizar para seu projeto

1. **Edite `.cursor/rules/core/RULE.md`**
   - Configure idioma preferido
   - Ajuste paths de documentação (`docs/`, `steering/`)
   - Defina hierarquia de autoridade

2. **Escolha seu code style**
   - Copie exemplo relevante de `.cursor/rules/code-style/examples/` para `.cursor/rules/code-style/RULE.md`
   - Customize conforme necessário

3. **Configure frontend (se aplicável)**
   - Copie exemplo de `.cursor/rules/frontend/examples/` para `.cursor/rules/frontend/RULE.md`
   - Adapte para sua stack

4. **Configure MCP (opcional)**
   - Renomeie `.cursor/mcp.json.example` para `.cursor/mcp.json`
   - Adicione suas credenciais de MCP servers
   - **Adicione `mcp.json` ao `.gitignore`!**

5. **Customize scripts Python (se usar docs workflow)**
   - Edite variáveis de configuração em `check_steering.py` e `update_fontes_recencia.py`
   - Adapte função `authority()` para suas categorias de documentos

### 3. Começar a usar

O Cursor AI agora aplicará automaticamente as regras configuradas!

## Estrutura

```
.cursor/
├── mcp.json.example          # Template de configuração MCP
└── rules/                    # Regras modulares
    ├── core/                 # Diretrizes globais
    ├── code-style/           # Padrões de código + exemplos
    ├── frontend/             # Convenções frontend + exemplos
    ├── git/                  # Padrões Git (Conventional Commits)
    ├── docs-workflow/        # Workflow de documentação + scripts
    ├── observation-log/      # Template de log de observações
    ├── task-execute/         # Fluxo de execução de tasks
    └── task-planning/        # Spec-driven development (EARS)

examples/
├── task-structure/           # Template de Spec (requirements, design, tasks)
└── project-structures/       # Exemplos de estruturas (fullstack, mobile, monorepo)
```

## Principais Features

### 1. Sistema de Regras Modular

Cada regra em diretório próprio com `RULE.md`:

```markdown
---
description: "Descrição da regra"
alwaysApply: true
---

# Conteúdo da regra
```

- **always apply**: Diretrizes globais aplicadas automaticamente
- **specific domain**: Regras contextuais ativadas quando necessário

### 2. Spec-Driven Development

Workflow para mudanças complexas:
1. **Requirements** (EARS - Easy Approach to Requirements Syntax)
2. **Design** (alternativas, trade-offs, contratos)
3. **Tasks** (lista executável com DoD)

Estrutura:
```
tasks/
└── task-[feat|fix|refac]-[nome]-[000..999]/
    ├── requirements.md
    ├── design.md
    └── tasks.md
```

### 3. Task Execution Flow

Fluxo obrigatório para cada task:
1. Coleta de contexto
2. Proposta e aprovação
3. Implementação incremental
4. Revisão (lint, build, tests)
5. Atualização do Spec
6. Documentação
7. Commit e push

### 4. Docs Workflow + Scripts Python

Auditoria automática de documentação:

- **check_steering.py**: Valida links e consistência
- **update_fontes_recencia.py**: Gera tabela de recência (Git + mtime)

```bash
python .cursor/rules/docs-workflow/scripts/check_steering.py
python .cursor/rules/docs-workflow/scripts/update_fontes_recencia.py
```

### 5. Exemplos de Code Style

Guias completos para múltiplas stacks:
- React + TypeScript + Tailwind + Zustand
- Python + Django + pytest + black
- Node.js + Express + TypeScript + Jest
- Vue 3 + Composition API + Pinia

Cada exemplo inclui:
- Convenções de nomeação
- Estrutura de arquivos
- Patterns e anti-patterns
- Testes
- Formatação e linting

### 6. Exemplos de Estruturas de Projeto

Referências completas:
- **Fullstack Web**: Monorepo com frontend (React) + backend (Node) + shared
- **Mobile App**: React Native + Expo com navegação tipada
- **Monorepo**: Múltiplas apps (web, mobile, admin, api) + packages compartilhados

## Como Usar

### Criando uma nova task (complexa)

```bash
# 1. Criar diretório de task
mkdir -p tasks/task-feat-auth-000

# 2. Usar templates
cp cursor_boilerplate/examples/task-structure/* tasks/task-feat-auth-000/

# 3. Preencher requirements.md (EARS)
# 4. Preencher design.md (alternativas, contratos, plano)
# 5. Preencher tasks.md (lista executável com DoD)

# 6. Executar tasks seguindo o fluxo task-execute
```

### Atualizando documentação

```bash
# Após mudanças em docs/, steering/, etc
python .cursor/rules/docs-workflow/scripts/update_fontes_recencia.py

# Verificar consistência de steering
python .cursor/rules/docs-workflow/scripts/check_steering.py
```

### Adicionando observações rápidas

Edite `.cursor/rules/observation-log/RULE.md`:

```markdown
## Observações
- [Categoria] Sua observação aqui
```

## Customização Avançada

Veja [CUSTOMIZATION_GUIDE.md](CUSTOMIZATION_GUIDE.md) para:
- Como adicionar novas regras
- Como adaptar scripts Python
- Como criar regras específicas de domínio
- Troubleshooting comum

## Quando NÃO usar este boilerplate

- ❌ Projeto trivial (< 100 linhas de código)
- ❌ Prototipagem rápida/descartável
- ❌ Time grande com processos já estabelecidos (pode conflitar)
- ✅ Solo dev ou time pequeno
- ✅ Projeto médio/grande com necessidade de consistência
- ✅ Necessidade de rastreabilidade e auditoria

## Filosofia

Este boilerplate segue princípios de Solo Dev:
- **Simplicidade**: Evitar over-engineering
- **Consistência**: Padrões claros e aplicados automaticamente
- **Rastreabilidade**: Tudo documentado e auditável
- **Pragmatismo**: Ferramentas que economizam tempo, não burocratizam

## Contribuindo

Este é um boilerplate genérico. Para contribuir:
1. Mantenha genérico (sem informações de projeto específico)
2. Adicione exemplos para novas stacks em `examples/`
3. Documente bem suas adições
4. Teste em projeto real antes de propor

## Licença

[MIT License](LICENSE) - Use livremente em projetos comerciais e pessoais.

## Créditos

Baseado em padrões e práticas de:
- Cursor AI Rules System
- EARS (Easy Approach to Requirements Syntax)
- Spec-driven Development
- Conventional Commits
- Solo Dev best practices

---

**Versão**: 1.0.0  
**Última atualização**: 2024-12

