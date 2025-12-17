# Scripts de Workflow de Documentação

Este diretório contém scripts auxiliares para manutenção de documentação consistente e rastreável.

## Scripts Disponíveis

### `check_steering.py`
Valida links e consistência entre documentação normativa (steering) e documentação completa (docs).

**O que verifica:**
- Links quebrados em arquivos markdown do diretório steering
- Referências a documentação legacy (aviso)
- Consistência de links entre steering e docs

**Uso:**
```bash
python .cursor/rules/docs-workflow/scripts/check_steering.py
```

**Exit codes:**
- `0`: Tudo OK
- `1`: Erros encontrados (links quebrados)
- `2`: Diretório steering não encontrado

**Customização:**
Edite as constantes no início do arquivo:
- `STEERING_SUBDIR`: Diretório de arquivos normativos (padrão: `steering`)
- `DOCS_SUBDIR`: Diretório de documentação completa (padrão: `docs`)
- `LEGACY_SUBDIR`: Subdiretório de docs legadas (padrão: `docs/legacy`)

---

### `update_fontes_recencia.py`
Gera arquivo de auditoria com todos os documentos markdown, ordenados por recência (Git + mtime).

**O que faz:**
- Escaneia todos os arquivos `.md` no repositório
- Obtém data do último commit Git para cada arquivo
- Obtém data de modificação local (mtime)
- Classifica documentos por autoridade/categoria
- Gera tabela markdown ordenada por recência

**Uso:**
```bash
python .cursor/rules/docs-workflow/scripts/update_fontes_recencia.py
```

**Saída:**
Por padrão, gera `docs/99-apendice/fontes-e-recencia.md`

**Customização:**

1. **Destino do arquivo gerado:**
   ```python
   OUT_SUBPATH = "docs/99-apendice/fontes-e-recencia.md"
   ```

2. **Diretórios a ignorar:**
   ```python
   SKIP_PREFIXES = (
       "node_modules",
       "dist",
       "build",
       # adicione mais conforme necessário
   )
   ```

3. **Categorias de documentos (função `authority()`):**
   
   Esta é a parte mais importante a customizar! A função `authority()` determina a categoria e nível de autoridade de cada documento baseado em seu path.
   
   Exemplo atual:
   ```python
   def authority(rel: str) -> Tuple[str, str]:
       if rel.startswith("steering/"):
           return ("Normativo", "steering")
       if rel.startswith("docs/"):
           return ("Docs", "docs")
       return ("Outro", "repo")
   ```
   
   Adapte para suas categorias:
   - **Normativo**: Regras oficiais, steering, .cursor/rules
   - **Docs**: Documentação geral
   - **Requisito**: Specs, requirements, tasks
   - **Insumo**: Prompts, templates, rascunhos
   - **Derivado**: Documentação gerada automaticamente
   - **Legado**: Documentação antiga

---

## Integração no Workflow

### Quando rodar `check_steering.py`
- Antes de commit/merge de mudanças em documentação normativa
- Em CI/CD para validar PRs que modificam steering/docs
- Após refatorações grandes de estrutura de docs

### Quando rodar `update_fontes_recencia.py`
- Após mudanças significativas em documentação
- Periodicamente (semanal/mensal) para manter auditoria atualizada
- Antes de releases para snapshot do estado da documentação

### Git Hooks (opcional)
Você pode configurar pre-commit hooks para rodar automaticamente:

```bash
# .git/hooks/pre-commit
#!/bin/bash
python .cursor/rules/docs-workflow/scripts/check_steering.py
if [ $? -ne 0 ]; then
    echo "Erro: Links quebrados no steering!"
    exit 1
fi
```

---

## Requisitos
- Python 3.7+
- Git instalado e acessível via PATH
- Repositório Git inicializado

## Troubleshooting

### "git: command not found"
Certifique-se de que Git está instalado e no PATH.

### "AVISO: diretório steering não encontrado"
Normal se seu projeto não usa diretório `steering/`. Customize `STEERING_SUBDIR` ou ignore o aviso.

### Scripts não encontram root do repo
Os scripts tentam usar `git rev-parse --show-toplevel`. Se falhar, fazem fallback para `os.getcwd()`. Execute sempre do diretório do projeto.

### Caracteres especiais em paths Windows
Os scripts normalizam paths Windows (`\` -> `/`) automaticamente.

---

## Licença
Mesma licença do projeto principal.

