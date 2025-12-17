# Guia de Customização

Este guia detalha como adaptar o boilerplate para seu projeto específico.

## Índice
- [Primeiros Passos](#primeiros-passos)
- [Customizando Regras Core](#customizando-regras-core)
- [Escolhendo Code Style](#escolhendo-code-style)
- [Adaptando Scripts Python](#adaptando-scripts-python)
- [Adicionando Novas Regras](#adicionando-novas-regras)
- [Estruturas de Projeto](#estruturas-de-projeto)
- [MCP Configuration](#mcp-configuration)
- [Troubleshooting](#troubleshooting)

---

## Primeiros Passos

### 1. Decisões iniciais

Antes de começar, defina:

**Estrutura de documentação:**
- [ ] Usar `docs/` como fonte principal de documentação?
- [ ] Usar `steering/` para documentos normativos curtos?
- [ ] Criar `tasks/` para Spec-driven development?

**Stack:**
- [ ] Frontend: React / Vue / Angular / Next.js / Nuxt / outro?
- [ ] Backend: Node / Python / outro?
- [ ] Mobile: React Native / Flutter / nativo?
- [ ] Monorepo ou projeto único?

**Idioma:**
- [ ] Português (Brasil)
- [ ] Inglês
- [ ] Outro

### 2. Checklist de instalação

```bash
# 1. Copiar estrutura
cp -r cursor_boilerplate/.cursor /seu-projeto/

# 2. Adicionar ao .gitignore
echo ".cursor/mcp.json" >> /seu-projeto/.gitignore

# 3. Copiar exemplos relevantes (opcional)
cp -r cursor_boilerplate/examples /seu-projeto/
```

---

## Customizando Regras Core

### `.cursor/rules/core/RULE.md`

Este é o coração do sistema. Customize:

#### 1. Idioma

```markdown
- Responder sempre em **[SEU IDIOMA]**.
```

Opções:
- `Português (Brasil)`
- `English`
- `Español`
- `Français`

#### 2. Fonte da verdade

```markdown
## Fonte da verdade
- Documentação completa e normativa: `docs/` (ou seu diretório)
- `steering/` (se usado): conteúdo normativo curto
```

**Se NÃO usar `steering/`:**
```markdown
## Fonte da verdade
- Documentação: `docs/`
- Especificações: `specs/`
```

**Se usar estrutura diferente:**
```markdown
## Fonte da verdade
- Documentação: `documentation/`
- ADRs: `decisions/`
- RFCs: `proposals/`
```

#### 3. Hierarquia de autoridade

```markdown
## Conflitos entre docs
- Prioridade: [AJUSTE AQUI]
```

Exemplos:
- `ADRs > docs > READMEs`
- `specs/ > docs/ > comentários`
- `documentação oficial > wiki interna`

---

## Escolhendo Code Style

### Passo 1: Identifique sua stack

| Stack | Exemplo | Localização |
|-------|---------|-------------|
| React + TS | Vite, CRA | `.cursor/rules/code-style/examples/react-typescript.md` |
| Python + Django | Web app | `.cursor/rules/code-style/examples/python-django.md` |
| Node + Express | API REST | `.cursor/rules/code-style/examples/nodejs-express.md` |
| Vue 3 + TS | SPA, Nuxt | `.cursor/rules/code-style/examples/vue-typescript.md` |

### Passo 2: Copie o exemplo

```bash
# Exemplo: React + TypeScript
cp .cursor/rules/code-style/examples/react-typescript.md \
   .cursor/rules/code-style/RULE.md
```

### Passo 3: Customize

Edite `.cursor/rules/code-style/RULE.md`:

```markdown
# Adicione seções específicas do seu projeto

## Arquitetura específica
[Suas camadas, fluxo de dados, etc]

## Bibliotecas do projeto
[Libs específicas que você usa]

## Conventions internas
[Prefixos, sufixos, patterns específicos]
```

### Passo 4: Remova o que não usar

Se não usar Zustand, remova a seção Zustand.  
Se não usar Tailwind, remova a seção Tailwind.

**Mantenha só o relevante!**

---

## Adaptando Scripts Python

Os scripts em `.cursor/rules/docs-workflow/scripts/` precisam de customização.

### `check_steering.py`

#### Configuração básica

No topo do arquivo, ajuste:

```python
# Diretório raiz do steering (normativo curto)
STEERING_SUBDIR = "steering"  # ← CUSTOMIZE

# Diretório de documentação completa
DOCS_SUBDIR = "docs"  # ← CUSTOMIZE

# Subdiretório de documentação legacy
LEGACY_SUBDIR = "docs/legacy"  # ← CUSTOMIZE
```

**Exemplos:**
```python
# Sem steering, apenas docs
STEERING_SUBDIR = "docs/official"
DOCS_SUBDIR = "docs"

# Estrutura diferente
STEERING_SUBDIR = "specifications"
DOCS_SUBDIR = "documentation"
```

#### Se não usar steering

Opção 1: Desabilite o script (não rode)  
Opção 2: Adapte para validar outros links:

```python
# Validar links em qualquer diretório
for md_file in iter_md_files(DOCS_SUBDIR):
    # validação de links
```

### `update_fontes_recencia.py`

#### Configuração básica

```python
# Arquivo de saída
OUT_SUBPATH = "docs/99-apendice/fontes-e-recencia.md"  # ← CUSTOMIZE

# Diretórios a ignorar
SKIP_PREFIXES = (
    "node_modules",
    "dist",
    # Adicione mais conforme necessário
)
```

#### Customizar categorias (função `authority()`)

Esta é a parte mais importante! A função `authority()` classifica cada documento.

**Template:**
```python
def authority(rel: str) -> Tuple[str, str]:
    """
    Retorna (nivel_autoridade, contexto).
    """
    rel = rel.replace("\\", "/")
    
    # Detectar legacy
    legacy = None
    if rel.startswith("docs/old/"):
        legacy = "Legado"
    
    # Suas categorias aqui
    if rel.startswith("specs/"):
        return (legacy or "Requisito", "specs")
    
    if rel.startswith("docs/adr/"):
        return (legacy or "Decisão", "ADR")
    
    if rel.startswith("docs/"):
        return (legacy or "Docs", "docs")
    
    return (legacy or "Outro", "repo")
```

**Exemplos de categorias:**

| Nível | Significado | Exemplos |
|-------|-------------|----------|
| Normativo | Regras oficiais | `steering/`, `.cursor/rules/` |
| Decisão | ADRs, RFCs | `docs/adr/`, `decisions/` |
| Requisito | Specs, requirements | `tasks/`, `specs/` |
| Docs | Documentação geral | `docs/` |
| Insumo | Rascunhos, templates | `templates/`, `drafts/` |
| Derivado | Gerado automaticamente | `docs/api/` (auto-generated) |
| Legado | Documentação antiga | `docs/legacy/` |

---

## Adicionando Novas Regras

### Quando adicionar uma regra?

- ✅ Padrão específico que se repete no projeto
- ✅ Convenção que precisa ser lembrada
- ✅ Workflow crítico para o projeto
- ❌ Informação que muda frequentemente
- ❌ Detalhes triviais

### Estrutura de uma regra

```
.cursor/rules/
└── nome-da-regra/
    └── RULE.md
```

### Template de RULE.md

```markdown
---
description: "Descrição curta da regra"
alwaysApply: true  # ou false
---

# Título da Regra

Contexto e motivação.

## Regras
- [Regra 1]
- [Regra 2]

## Exemplos

### Exemplo 1
\`\`\`typescript
// código exemplo
\`\`\`

### Anti-pattern
\`\`\`typescript
// o que evitar
\`\`\`

## Customização
Como adaptar esta regra para contextos diferentes.
```

### Exemplo real: Backend Rule

```markdown
---
description: "Always apply: backend (Node.js + Express)"
alwaysApply: true
---

# Backend - Node.js + Express

## Stack
- Node.js 20
- Express 4
- TypeScript 5
- PostgreSQL 15

## Arquitetura
Camadas: Controller -> Service -> Repository

## Convenções
- Controllers: sufixo `Controller`
- Services: sufixo `Service`
- Repositories: sufixo `Repository`

## Exemplo
\`\`\`typescript
// UserController.ts
export class UserController {
  constructor(private userService: UserService) {}
  
  async getUsers(req: Request, res: Response) {
    const users = await this.userService.findAll();
    res.json(users);
  }
}
\`\`\`
```

### Quando usar `alwaysApply: true` vs `false`

**`alwaysApply: true`** (sempre aplicado):
- Regras core do projeto
- Convenções fundamentais
- Workflow obrigatório

**`alwaysApply: false`** (aplicado quando relevante):
- Regras de domínio específico
- Guidelines opcionais
- Referências de consulta

---

## Estruturas de Projeto

### Como usar os exemplos

Em `examples/project-structures/`:
- `fullstack-web.md`: Monorepo com frontend + backend
- `mobile-app.md`: React Native + Expo
- `monorepo.md`: Múltiplas apps + packages

**Não copie cegamente!** Use como referência e adapte.

### Adaptando para sua estrutura

1. **Leia o exemplo mais próximo** da sua estrutura
2. **Mapeie diferenças**:
   - Meus diretórios são diferentes?
   - Minha stack é diferente?
   - Minha arquitetura é diferente?
3. **Adapte as regras** (especialmente `core/RULE.md` e `code-style/RULE.md`)
4. **Documente** sua estrutura em `docs/00-start-here/estrutura-do-projeto.md`

### Exemplo: Adaptando Monorepo

Se você usa Turborepo + pnpm workspaces:

1. Copie exemplo: `examples/project-structures/monorepo.md`
2. Adapte `.cursor/rules/core/RULE.md`:
   ```markdown
   ## Estrutura (Monorepo)
   - Apps: `apps/` (web, mobile, api)
   - Packages: `packages/` (ui, types, utils)
   - Build: Turborepo
   - Package manager: pnpm
   ```
3. Adapte imports nas regras de code-style:
   ```typescript
   import { User } from '@repo/types';
   import { Button } from '@repo/ui';
   ```

---

## MCP Configuration

### O que é MCP?

Model Context Protocol - protocolo para conectar Cursor a serviços externos (Supabase, Firebase, APIs customizadas).

### Setup básico

```bash
# 1. Copiar template
cp .cursor/mcp.json.example .cursor/mcp.json

# 2. Adicionar ao .gitignore
echo ".cursor/mcp.json" >> .gitignore

# 3. Editar com suas credenciais
```

### Exemplos de configuração

#### Supabase

```json
{
  "mcpServers": {
    "supabase": {
      "url": "https://mcp.supabase.com/mcp?project_ref=SEU_PROJECT_REF"
    }
  }
}
```

#### Firebase (exemplo)

```json
{
  "mcpServers": {
    "firebase": {
      "url": "https://mcp.firebase.com/mcp",
      "config": {
        "projectId": "SEU_FIREBASE_PROJECT_ID"
      }
    }
  }
}
```

#### API customizada

```json
{
  "mcpServers": {
    "custom-api": {
      "url": "https://sua-api.example.com/mcp",
      "headers": {
        "Authorization": "Bearer SEU_TOKEN_AQUI"
      }
    }
  }
}
```

### Segurança

**NUNCA commite `mcp.json`!**

```bash
# .gitignore
.cursor/mcp.json
```

Use variáveis de ambiente se necessário:
```json
{
  "mcpServers": {
    "supabase": {
      "url": "${SUPABASE_MCP_URL}"
    }
  }
}
```

---

## Troubleshooting

### Scripts Python não funcionam

**Sintoma**: `ModuleNotFoundError` ou `git: command not found`

**Solução**:
1. Certifique-se de ter Python 3.7+ instalado
2. Certifique-se de ter Git instalado e no PATH
3. Execute do diretório raiz do projeto

```bash
# Testar
python --version  # deve mostrar 3.7+
git --version     # deve mostrar versão do Git

# Executar
python .cursor/rules/docs-workflow/scripts/check_steering.py
```

### Cursor não aplica as regras

**Sintoma**: Cursor parece ignorar suas regras

**Checklist**:
- [ ] Arquivos estão em `.cursor/rules/`?
- [ ] Cada regra tem `RULE.md`?
- [ ] Frontmatter YAML está correto?
- [ ] `alwaysApply: true` está definido?

**Frontmatter correto:**
```markdown
---
description: "Descrição"
alwaysApply: true
---

# Conteúdo
```

### Regras conflitantes

**Sintoma**: Cursor dá respostas inconsistentes

**Solução**:
1. Revise todas as regras com `alwaysApply: true`
2. Certifique-se de não haver contradições
3. Defina hierarquia clara em `core/RULE.md`

### Scripts Python não encontram diretórios

**Sintoma**: `AVISO: diretório steering não encontrado`

**Solução**:
1. Edite as constantes no topo do script:
   ```python
   STEERING_SUBDIR = "seu-diretorio"
   ```
2. Ou crie os diretórios esperados:
   ```bash
   mkdir -p steering docs
   ```

### Performance ruim com muitos arquivos

**Sintoma**: Scripts Python demoram muito

**Solução**:
Adicione mais diretórios a `SKIP_PREFIXES`:
```python
SKIP_PREFIXES = (
    "node_modules",
    "dist",
    "build",
    ".git",
    ".next",
    "coverage",
    # seus diretórios pesados aqui
)
```

---

## Perguntas Frequentes

### Posso usar sem `steering/`?

Sim! Remova referências a `steering/` em:
- `.cursor/rules/core/RULE.md`
- `.cursor/rules/docs-workflow/RULE.md`
- Scripts Python (configure para validar apenas `docs/`)

### Posso usar sem Spec-driven development?

Sim! As regras `task-planning` e `task-execute` são opcionais.  
Mantenha se quiser workflow estruturado, remova se preferir mais liberdade.

### Posso usar em projeto existente?

Sim! Basta copiar `.cursor/` para o projeto e customizar.  
As regras não interferem com código existente.

### Posso usar em time?

Sim, mas:
- Alinhamento necessário sobre workflows
- Todos devem usar Cursor
- Pode precisar ajustes para contexto de time (vs solo dev)

### Posso modificar os scripts Python?

Sim! Eles são templates. Adapte à vontade.

### Como atualizar o boilerplate?

Se o boilerplate for atualizado:
1. Baixe nova versão
2. Compare com sua versão customizada
3. Merge manual das mudanças relevantes

**Não sobrescreva cegamente!** Suas customizações serão perdidas.

---

## Próximos Passos

1. ✅ Instale o boilerplate
2. ✅ Customize regras core
3. ✅ Escolha code style
4. ✅ Configure MCP (opcional)
5. ✅ Teste com uma task pequena
6. ✅ Ajuste conforme necessário
7. ✅ Documente suas customizações

**Dica**: Mantenha um `docs/customizacoes-cursor.md` listando suas adaptações!

---

**Dúvidas?** Consulte:
- [README.md](README.md) - Overview geral
- `examples/` - Exemplos completos
- `.cursor/rules/*/RULE.md` - Regras específicas
