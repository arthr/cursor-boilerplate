#!/usr/bin/env python3
"""
Script de auditoria de recência de documentos.

Este script gera um arquivo markdown com tabela de todos os documentos .md,
ordenados por data de último commit Git e data de modificação local.

Configuração:
- Customize a função authority() para suas categorias de documentos
- Ajuste SKIP_PREFIXES para ignorar diretórios
- Configure OUT_PATH para o destino do arquivo gerado

Uso:
    python update_fontes_recencia.py
"""

import datetime
import os
import subprocess
from typing import List, Tuple


# ============================================================================
# CONFIGURAÇÃO - Adapte para seu projeto
# ============================================================================

# Arquivo de saída (relativo ao root do repo)
OUT_SUBPATH = "docs/99-apendice/fontes-e-recencia.md"

# Diretórios a ignorar
SKIP_PREFIXES = (
    "node_modules",
    "dist",
    "build",
    ".git",
    ".vscode",
    ".cursor",
    "venv",
    "env",
    "__pycache__",
    # Descomente a linha abaixo para ignorar docs/legacy
    # "docs/legacy",
)

# ============================================================================


def git_repo_root() -> str:
    """Obtém o root do repositório Git."""
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=os.path.dirname(__file__),
            stderr=subprocess.DEVNULL,
        ).decode("utf-8", errors="replace").strip()
        return out
    except Exception:
        # Fallback: usar diretório atual
        return os.getcwd()


ROOT = git_repo_root()
OUT_PATH = os.path.join(ROOT, OUT_SUBPATH)


def authority(rel: str) -> Tuple[str, str]:
    """
    Determina a autoridade/categoria de um documento baseado em seu path.
    
    Retorna uma tupla (nível_de_autoridade, contexto).
    
    CUSTOMIZE ESTA FUNÇÃO para sua estrutura de projeto!
    
    Exemplos de categorias:
    - "Normativo": Documentos oficiais, regras, steering
    - "Docs": Documentação geral
    - "Requisito": Especificações, requirements
    - "Insumo": Prompts, templates
    - "Legado": Documentação antiga
    - "Derivado": Documentação gerada automaticamente
    """
    rel = rel.replace("\\", "/")
    legacy = None
    
    # Detectar se é legacy
    if rel.startswith("docs/legacy/"):
        legacy = "Legado"
    
    # Categorizar por path (customize conforme necessário)
    if rel.startswith("steering/"):
        return (legacy or "Normativo", "steering")
    
    if rel.startswith("tasks/"):
        return (legacy or "Requisito", "tasks")
    
    if rel.startswith(".cursor/rules/"):
        return (legacy or "Normativo", ".cursor/rules")
    
    if rel.startswith("docs/screens/"):
        return (legacy or "Requisito_UX", "docs/screens")
    
    if rel.startswith("docs/generated/"):
        return (legacy or "Derivado", "docs/generated")
    
    if rel.startswith("docs/prompts/") or "PROMPT-" in rel:
        return (legacy or "Insumo", "prompts")
    
    if rel.startswith("docs/"):
        return (legacy or "Docs", "docs")
    
    # Padrão
    return (legacy or "Outro", "repo")


def git_last_commit_iso(rel_path: str) -> str:
    """Obtém a data do último commit que modificou um arquivo."""
    try:
        out = subprocess.check_output(
            ["git", "log", "-1", "--format=%cI", "--", rel_path],
            cwd=ROOT,
            stderr=subprocess.DEVNULL,
        ).decode("utf-8", errors="replace").strip()
        return out
    except Exception:
        return ""


def iter_md_files() -> List[str]:
    """Itera todos os arquivos .md no repositório (exceto ignorados)."""
    md_files: List[str] = []
    
    for dirpath, _dirnames, filenames in os.walk(ROOT):
        rel_dir = os.path.relpath(dirpath, ROOT).replace("\\", "/")
        
        # Ignorar diretórios na lista SKIP_PREFIXES
        if any(rel_dir.startswith(p.replace("\\", "/")) for p in SKIP_PREFIXES):
            continue

        for fn in filenames:
            if fn.lower().endswith(".md"):
                abs_path = os.path.join(dirpath, fn)
                
                # Evitar auto-inclusão do arquivo gerado
                if os.path.abspath(abs_path) == os.path.abspath(OUT_PATH):
                    continue
                
                md_files.append(abs_path)

    return md_files


def main() -> None:
    """Função principal: gera arquivo de auditoria de recência."""
    rows: List[Tuple[str, str, str, str, str]] = []

    # Coletar informações de todos os arquivos .md
    for abs_path in iter_md_files():
        rel = os.path.relpath(abs_path, ROOT).replace("\\", "/")
        
        # Obter mtime (última modificação local)
        st = os.stat(abs_path)
        mtime = datetime.datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds")
        
        # Obter data do último commit
        git_date = git_last_commit_iso(rel)
        
        # Determinar autoridade
        level, ctx = authority(rel)
        
        rows.append((git_date or "", mtime, level, ctx, rel))

    # Ordenar por Git date desc, depois mtime desc
    rows.sort(key=lambda r: (r[0], r[1]), reverse=True)

    # Criar diretório de saída se não existir
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)

    # Gerar conteúdo markdown
    out: List[str] = []
    out.append("# Fontes e Recência (Git + mtime)\n")
    out.append(
        "Este arquivo registra as fontes .md usadas como insumo para a documentação "
        "e aplica critério de recência baseado em Git.\n"
    )
    out.append("**Gerado automaticamente** - Não editar manualmente.\n")
    out.append(f"**Última atualização**: {datetime.datetime.now().isoformat(timespec='seconds')}\n")
    
    out.append("## Regras de Precedência\n")
    out.append(
        "- **Autoridade por contexto**: Documentos normativos (steering, .cursor/rules) "
        "têm prioridade sobre documentação geral. Conteúdo legacy tem menor prioridade.\n"
    )
    out.append(
        "- **Recência**: Dentro do mesmo nível de autoridade, documentos mais recentes "
        "(por data de commit Git) têm preferência.\n"
    )
    
    out.append("## Tabela (ordenada por Git desc, depois mtime)\n")
    out.append("| Último Commit Git | mtime Local | Autoridade | Contexto | Arquivo |")
    out.append("|---|---|---|---|---|")

    for git_date, mtime, level, ctx, rel in rows:
        out.append(f"| {git_date or '-'} | {mtime} | {level} | {ctx} | {rel} |")

    # Escrever arquivo
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")

    print(f"✓ Gerado: {OUT_PATH}")
    print(f"  Total de arquivos: {len(rows)}")


if __name__ == "__main__":
    main()

