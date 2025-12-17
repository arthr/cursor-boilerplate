# Estrutura de Projeto - Monorepo

Exemplo de monorepo completo com múltiplas aplicações e packages compartilhados.

## Overview

**Stack**:
- Frontend Web: Next.js
- Frontend Mobile: React Native + Expo
- Backend API: Node.js + Express
- Admin Dashboard: React + Vite
- Packages compartilhados: types, ui, utils
- Build system: Turborepo
- Package manager: pnpm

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
│       ├── mobile/
│       ├── git/
│       ├── task-execute/
│       ├── task-planning/
│       └── docs-workflow/
│
├── docs/
│   ├── 00-start-here/
│   ├── 01-arquitetura/
│   ├── 02-apps/
│   │   ├── web.md
│   │   ├── mobile.md
│   │   ├── admin.md
│   │   └── api.md
│   ├── 03-packages/
│   │   ├── ui.md
│   │   ├── types.md
│   │   └── utils.md
│   └── 99-apendice/
│
├── steering/
│   ├── product.md
│   ├── tech.md
│   └── structure.md
│
├── tasks/
│   └── task-*/
│
├── apps/
│   ├── web/                    # Next.js web app
│   │   ├── app/
│   │   ├── components/
│   │   ├── public/
│   │   ├── package.json
│   │   └── tsconfig.json
│   │
│   ├── mobile/                 # React Native app
│   │   ├── src/
│   │   ├── app.json
│   │   ├── package.json
│   │   └── tsconfig.json
│   │
│   ├── admin/                  # React admin dashboard
│   │   ├── src/
│   │   ├── public/
│   │   ├── package.json
│   │   └── tsconfig.json
│   │
│   └── api/                    # Express API
│       ├── src/
│       ├── tests/
│       ├── package.json
│       └── tsconfig.json
│
├── packages/
│   ├── ui/                     # Componentes UI compartilhados
│   │   ├── src/
│   │   │   ├── Button.tsx
│   │   │   ├── Input.tsx
│   │   │   ├── Card.tsx
│   │   │   └── index.ts
│   │   ├── package.json
│   │   └── tsconfig.json
│   │
│   ├── types/                  # Types TypeScript compartilhados
│   │   ├── src/
│   │   │   ├── user.ts
│   │   │   ├── api.ts
│   │   │   ├── events.ts
│   │   │   └── index.ts
│   │   ├── package.json
│   │   └── tsconfig.json
│   │
│   ├── utils/                  # Utilities compartilhadas
│   │   ├── src/
│   │   │   ├── validation.ts
│   │   │   ├── formatting.ts
│   │   │   ├── constants.ts
│   │   │   └── index.ts
│   │   ├── package.json
│   │   └── tsconfig.json
│   │
│   ├── config/                 # Configs compartilhadas
│   │   ├── eslint/
│   │   ├── typescript/
│   │   └── tailwind/
│   │
│   └── tsconfig/               # TSConfig base
│       ├── base.json
│       ├── nextjs.json
│       ├── react.json
│       └── node.json
│
├── infrastructure/
│   ├── docker/
│   ├── k8s/
│   └── terraform/
│
├── scripts/
│   ├── setup.sh
│   ├── dev.sh
│   └── deploy.sh
│
├── .gitignore
├── .env.example
├── package.json
├── pnpm-workspace.yaml
├── turbo.json
└── README.md
```

---

## Configuração do Monorepo

### pnpm-workspace.yaml
```yaml
packages:
  - 'apps/*'
  - 'packages/*'
```

### turbo.json
```json
{
  "$schema": "https://turbo.build/schema.json",
  "globalDependencies": [".env"],
  "pipeline": {
    "build": {
      "dependsOn": ["^build"],
      "outputs": ["dist/**", ".next/**", "build/**"]
    },
    "dev": {
      "cache": false,
      "persistent": true
    },
    "lint": {
      "dependsOn": ["^lint"]
    },
    "test": {
      "dependsOn": ["^build"],
      "outputs": ["coverage/**"]
    },
    "type-check": {
      "dependsOn": ["^type-check"]
    }
  }
}
```

### Root package.json
```json
{
  "name": "monorepo-root",
  "private": true,
  "workspaces": [
    "apps/*",
    "packages/*"
  ],
  "scripts": {
    "dev": "turbo run dev",
    "dev:web": "turbo run dev --filter=web",
    "dev:mobile": "turbo run dev --filter=mobile",
    "dev:admin": "turbo run dev --filter=admin",
    "dev:api": "turbo run dev --filter=api",
    "build": "turbo run build",
    "test": "turbo run test",
    "lint": "turbo run lint",
    "type-check": "turbo run type-check",
    "clean": "turbo run clean && rm -rf node_modules"
  },
  "devDependencies": {
    "@repo/typescript-config": "workspace:*",
    "@repo/eslint-config": "workspace:*",
    "turbo": "^1.10.0",
    "typescript": "^5.2.0"
  }
}
```

---

## Package Configurations

### packages/types/package.json
```json
{
  "name": "@repo/types",
  "version": "0.0.0",
  "private": true,
  "main": "./src/index.ts",
  "types": "./src/index.ts",
  "scripts": {
    "type-check": "tsc --noEmit"
  },
  "devDependencies": {
    "@repo/typescript-config": "workspace:*",
    "typescript": "^5.2.0"
  }
}
```

### packages/ui/package.json
```json
{
  "name": "@repo/ui",
  "version": "0.0.0",
  "private": true,
  "main": "./src/index.ts",
  "types": "./src/index.ts",
  "scripts": {
    "lint": "eslint .",
    "type-check": "tsc --noEmit"
  },
  "dependencies": {
    "react": "^18.2.0",
    "@repo/types": "workspace:*"
  },
  "devDependencies": {
    "@repo/typescript-config": "workspace:*",
    "@repo/eslint-config": "workspace:*",
    "@types/react": "^18.2.0",
    "typescript": "^5.2.0"
  },
  "peerDependencies": {
    "react": "^18.2.0"
  }
}
```

### apps/web/package.json
```json
{
  "name": "web",
  "version": "0.0.0",
  "private": true,
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "lint": "next lint",
    "type-check": "tsc --noEmit"
  },
  "dependencies": {
    "next": "14.0.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "@repo/ui": "workspace:*",
    "@repo/types": "workspace:*",
    "@repo/utils": "workspace:*"
  },
  "devDependencies": {
    "@repo/typescript-config": "workspace:*",
    "@repo/eslint-config": "workspace:*",
    "@types/react": "^18.2.0",
    "typescript": "^5.2.0"
  }
}
```

---

## Adaptando Cursor Rules

### 1. Core Rule - Monorepo Context

Adapte `.cursor/rules/core/RULE.md`:

```markdown
## Estrutura (Monorepo)
- Apps: `apps/` (web, mobile, admin, api)
- Packages: `packages/` (ui, types, utils, config)
- Cada app/package tem seu próprio package.json e tsconfig
- Dependências entre workspaces: `"@repo/package": "workspace:*"`

## Fonte da Verdade
- Documentação geral: `docs/`
- Documentação de apps: `docs/02-apps/`
- Documentação de packages: `docs/03-packages/`
- Steering: `steering/`

## Workflow
- Rodar comandos globais: `pnpm [script]` (root)
- Rodar em workspace específico: `pnpm --filter=[workspace] [script]`
- Turbo para cache e paralelização
```

### 2. Code Style - Per Workspace

Adapte `.cursor/rules/code-style/RULE.md`:

```markdown
## Web App (apps/web)
- Next.js 14 + App Router
- Ver: .cursor/rules/frontend/examples/nextjs.md

## Mobile App (apps/mobile)
- React Native + Expo
- Ver: .cursor/rules/mobile/RULE.md

## Admin Dashboard (apps/admin)
- React + Vite
- Ver: .cursor/rules/frontend/examples/react-vite.md

## API (apps/api)
- Node.js + Express + TypeScript
- Ver: .cursor/rules/code-style/examples/nodejs-express.md

## Packages (packages/*)
- Pure TypeScript
- Sem side effects
- Exports explícitos
```

### 3. Imports - Monorepo Aliases

```typescript
// apps/web/src/components/UserCard.tsx
import { User } from '@repo/types';
import { Button, Card } from '@repo/ui';
import { formatDate } from '@repo/utils';

export function UserCard({ user }: { user: User }) {
  return (
    <Card>
      <h2>{user.name}</h2>
      <p>{formatDate(user.createdAt)}</p>
      <Button>View Profile</Button>
    </Card>
  );
}
```

---

## Comandos Úteis

```bash
# Instalar todas as dependências
pnpm install

# Dev - Todos os apps
pnpm dev

# Dev - App específico
pnpm dev:web
pnpm dev:mobile
pnpm dev:admin
pnpm dev:api

# Build tudo
pnpm build

# Build específico
turbo run build --filter=web
turbo run build --filter=api

# Testes
pnpm test
turbo run test --filter=api

# Lint
pnpm lint

# Type check
pnpm type-check

# Limpar node_modules e caches
pnpm clean

# Adicionar dependência a workspace específico
pnpm add react --filter=web
pnpm add express --filter=api

# Adicionar dependência de workspace
pnpm add @repo/types --filter=web
```

---

## TSConfig Sharing

### packages/tsconfig/base.json
```json
{
  "$schema": "https://json.schemastore.org/tsconfig",
  "compilerOptions": {
    "strict": true,
    "esModuleInterop": true,
    "skipLibCheck": true,
    "forceConsistentCasingInFileNames": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "moduleResolution": "bundler",
    "module": "ESNext",
    "target": "ES2022"
  }
}
```

### apps/web/tsconfig.json
```json
{
  "extends": "@repo/typescript-config/nextjs.json",
  "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx"],
  "exclude": ["node_modules"]
}
```

---

## Notas

### Vantagens desta estrutura
- ✅ Code sharing entre apps
- ✅ Types consistentes em todo o projeto
- ✅ Build cache com Turborepo
- ✅ Independência de apps (deploy separado)
- ✅ Configs compartilhadas (ESLint, TSConfig, Tailwind)

### Considerações
- Monorepo requer disciplina e boas práticas
- Builds podem ser lentos sem cache (use Turborepo)
- Versionamento de packages compartilhados requer cuidado
- CI/CD deve usar builds incrementais

### Quando usar Monorepo?
- ✅ Múltiplos apps que compartilham código
- ✅ Time grande que trabalha em múltiplos projetos
- ✅ Necessidade de types/utils compartilhados
- ❌ Projeto pequeno com único app
- ❌ Time pequeno ou solo dev (overkill)

---

## Referências
- [Turborepo](https://turbo.build/repo)
- [pnpm Workspaces](https://pnpm.io/workspaces)
- [Monorepo Tools](https://monorepo.tools/)
- [Vercel Monorepo Guide](https://vercel.com/blog/monorepos)

