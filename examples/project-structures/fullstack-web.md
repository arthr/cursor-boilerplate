# Estrutura de Projeto - Fullstack Web

Exemplo de estrutura de projeto fullstack com frontend e backend separados.

## Overview

**Stack**:
- Frontend: React + Vite + TypeScript + Tailwind
- Backend: Node.js + Express + TypeScript + PostgreSQL
- Infraestrutura: Docker, Nginx

**Arquitetura**: Monorepo com workspaces

---

## Estrutura de Diretórios

```
project-root/
├── .cursor/
│   ├── mcp.json
│   └── rules/
│       ├── core/
│       ├── code-style/
│       ├── frontend/
│       ├── backend/
│       ├── git/
│       ├── task-execute/
│       ├── task-planning/
│       └── docs-workflow/
│
├── docs/
│   ├── 00-start-here/
│   │   ├── index.md
│   │   ├── setup-local.md
│   │   └── estrutura-do-projeto.md
│   ├── 01-arquitetura/
│   │   ├── visao-geral.md
│   │   ├── frontend.md
│   │   └── backend.md
│   ├── 02-features/
│   │   ├── autenticacao.md
│   │   └── usuarios.md
│   └── 99-apendice/
│       └── fontes-e-recencia.md
│
├── steering/
│   ├── product.md
│   ├── tech.md
│   └── structure.md
│
├── tasks/
│   ├── task-feat-auth-000/
│   │   ├── requirements.md
│   │   ├── design.md
│   │   └── tasks.md
│   └── task-refac-api-001/
│       ├── requirements.md
│       ├── design.md
│       └── tasks.md
│
├── packages/
│   ├── frontend/
│   │   ├── public/
│   │   ├── src/
│   │   │   ├── components/
│   │   │   ├── pages/
│   │   │   ├── hooks/
│   │   │   ├── stores/
│   │   │   ├── services/
│   │   │   ├── types/
│   │   │   ├── lib/
│   │   │   ├── App.tsx
│   │   │   └── main.tsx
│   │   ├── tests/
│   │   ├── package.json
│   │   ├── vite.config.ts
│   │   └── tsconfig.json
│   │
│   ├── backend/
│   │   ├── src/
│   │   │   ├── controllers/
│   │   │   ├── services/
│   │   │   ├── repositories/
│   │   │   ├── models/
│   │   │   ├── middlewares/
│   │   │   ├── routes/
│   │   │   ├── types/
│   │   │   ├── config/
│   │   │   ├── utils/
│   │   │   ├── app.ts
│   │   │   └── server.ts
│   │   ├── tests/
│   │   ├── prisma/
│   │   │   └── schema.prisma
│   │   ├── package.json
│   │   └── tsconfig.json
│   │
│   └── shared/
│       ├── src/
│       │   ├── types/
│       │   │   ├── user.ts
│       │   │   ├── api.ts
│       │   │   └── index.ts
│       │   └── utils/
│       │       ├── validation.ts
│       │       └── index.ts
│       ├── package.json
│       └── tsconfig.json
│
├── infrastructure/
│   ├── docker/
│   │   ├── Dockerfile.frontend
│   │   ├── Dockerfile.backend
│   │   └── Dockerfile.nginx
│   ├── docker-compose.yml
│   ├── docker-compose.dev.yml
│   └── nginx/
│       └── nginx.conf
│
├── scripts/
│   ├── setup.sh
│   ├── dev.sh
│   └── deploy.sh
│
├── .gitignore
├── .env.example
├── package.json (root)
├── pnpm-workspace.yaml
└── README.md
```

---

## Adaptando Cursor Rules

### 1. Code Style

Adapte `.cursor/rules/code-style/RULE.md`:

```markdown
## Frontend (packages/frontend)
- Ver: .cursor/rules/code-style/examples/react-typescript.md

## Backend (packages/backend)
- Ver: .cursor/rules/code-style/examples/nodejs-express.md

## Shared (packages/shared)
- Apenas types e utilities puras
- Sem dependências de framework
- Exports explícitos em index.ts
```

### 2. Frontend Rules

Adapte `.cursor/rules/frontend/RULE.md`:

```markdown
## Estrutura
- Frontend em: packages/frontend/
- Ver exemplo completo: examples/react-vite.md

## Importações
- Shared types: import { User } from '@repo/shared/types'
- Components: import { Button } from '@/components/ui'
```

### 3. Backend Rules

Crie `.cursor/rules/backend/RULE.md` baseado em `code-style/examples/nodejs-express.md`:

```markdown
## Estrutura
- Backend em: packages/backend/
- Arquitetura: Camadas (Controller -> Service -> Repository)

## Importações
- Shared types: import { User } from '@repo/shared/types'
- Módulos internos: import { userService } from '@/services'
```

### 4. Docs Workflow

Adapte `.cursor/rules/docs-workflow/scripts/check_steering.py`:

```python
# Configuração
STEERING_SUBDIR = "steering"
DOCS_SUBDIR = "docs"
```

---

## Workspace Configuration

### pnpm-workspace.yaml
```yaml
packages:
  - 'packages/*'
```

### Root package.json
```json
{
  "name": "project-root",
  "private": true,
  "scripts": {
    "dev": "concurrently \"pnpm -F frontend dev\" \"pnpm -F backend dev\"",
    "build": "pnpm -r build",
    "test": "pnpm -r test",
    "lint": "pnpm -r lint",
    "type-check": "pnpm -r type-check"
  },
  "devDependencies": {
    "concurrently": "^8.0.0",
    "typescript": "^5.2.0"
  }
}
```

---

## Comandos Úteis

```bash
# Setup inicial
pnpm install

# Dev (frontend + backend)
pnpm dev

# Build tudo
pnpm build

# Testes
pnpm test

# Lint
pnpm lint

# Trabalhar em um workspace específico
pnpm -F frontend dev
pnpm -F backend dev
pnpm -F shared build

# Docker
docker-compose up
docker-compose -f docker-compose.dev.yml up
```

---

## Notas

### Vantagens desta estrutura
- ✅ Separação clara de responsabilidades
- ✅ Shared types entre frontend e backend
- ✅ Escalável para adicionar mais packages
- ✅ Cada package pode ter suas próprias rules

### Considerações
- Monorepo requer ferramenta de workspace (pnpm, yarn, npm workspaces, turborepo)
- Compartilhar código via package `shared` facilita manutenção
- Cursor Rules devem refletir esta estrutura

---

## Referências
- [pnpm Workspaces](https://pnpm.io/workspaces)
- [Turborepo](https://turbo.build/repo)
- [Monorepo Best Practices](https://monorepo.tools/)

