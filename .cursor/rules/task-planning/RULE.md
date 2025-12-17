---
description: "Always apply: Spec Driven Development + planning de tasks (Solo Dev)"
alwaysApply: true
---

## Objetivo
Quando uma mudança for grande/complexa (muitos arquivos, alto impacto, decisões arquiteturais), o agente deve criar um Spec com requirements (EARS), design e uma lista de tasks executáveis.

## Regra (criação do Spec)
Ao identificar uma mudança grande/complexa, o agente deve:
- Sugerir explicitamente o uso de Spec Driven Development.
- Criar um diretório de task em `./tasks/` (se tiver permissão no workspace).

### Estrutura obrigatória
Diretório:
- `./tasks/task-[feat|fix|refac]-[nome]-[000..999]/`

### Sufixo do diretório (versão do Spec)
- O sufixo numérico é um contador global de tasks do repo.
- A primeira Spec deve começar em `-000`.
- Quando uma nova Spec for criada, usar `-001`, `-002`, etc.
- Evitar renomear retroativamente diretórios já versionados; prefira criar a próxima versão para manter rastreabilidade.

Exemplos:
- `tasks/task-feat-authentication-000/`
- `tasks/task-refac-database-schema-001/`
- `tasks/task-fix-payment-flow-002/`

Arquivos:
- `requirements.md` (obrigatório, usando EARS)
- `design.md` (obrigatório)
- `tasks.md` (obrigatório)

## `requirements.md` (EARS)
Escrever requirements com EARS (Easy Approach to Requirements Syntax), preferindo frases objetivas.

### Padrões EARS:
- **Ubiquitous**: O sistema deve [requisito].
- **Event-driven**: Quando [evento/condição], o sistema deve [resposta].
- **State-driven**: Enquanto [estado], o sistema deve [comportamento].
- **Optional**: Onde [recurso incluído], o sistema deve [capacidade].
- **Unwanted**: Se [condição indesejada], o sistema deve [tratamento].

Exemplos:
- Quando o usuário submeter o formulário de login, o sistema deve validar as credenciais.
- Enquanto o processo estiver em andamento, o sistema deve exibir um indicador de loading.
- Se uma requisição falhar, o sistema deve exibir mensagem de erro e permitir retry.

## `design.md`
Deve conter:
- **Contexto**: Por que esta mudança é necessária
- **Alternativas consideradas**: Diferentes abordagens e trade-offs
- **Solução escolhida**: Decisão e justificativa
- **Contratos**: Tipos, eventos, APIs, interfaces (se aplicável)
- **Plano incremental**: Passo a passo de migração/implementação
- **Riscos e mitigação**: O que pode dar errado e como prevenir

## `tasks.md` (lista executável)
### Legenda (obrigatória no topo)
- `[ ]` - Pendente
- `[~]` - Aguardando Revisão
- `[x]` - Finalizada
- `[-]` - Cancelada

### Regras
- Cada item deve ter DoD (Definition of Done).
- Preferir granularidade: 1 task pequena = 1 commit.
- Ordem deve minimizar churn (primeiro compatibilidade/paths, depois refatoração, depois melhorias).
- Atualizar os status ao longo do fluxo (ver rule `task-execute`).

### Exemplo de estrutura:
```markdown
# Tasks

## Legenda
- [ ] Pendente
- [~] Aguardando Revisão
- [x] Finalizada
- [-] Cancelada

## Lista
- [ ] Task 1: Criar estrutura base
  - **DoD**: Diretórios criados, arquivos base commitados
- [ ] Task 2: Implementar lógica principal
  - **DoD**: Código implementado, testes passando
- [ ] Task 3: Documentar API
  - **DoD**: README atualizado, exemplos adicionados
```

## Customização
- Adapte a estrutura de diretórios conforme necessário.
- Ajuste o nível de detalhe nos requirements conforme complexidade do projeto.
- Configure templates de Spec customizados se preferir.

