#!/usr/bin/env python3
"""
Script de validação de links e consistência entre steering e docs.

Este script verifica:
- Links quebrados em arquivos markdown do diretório steering
- Referências a documentação legacy
- Consistência entre steering e docs

Configuração:
- STEERING_DIR: Diretório de arquivos normativos curtos (padrão: steering/)
- DOCS_DIR: Diretório de documentação completa (padrão: docs/)
- Ajuste as constantes abaixo conforme sua estrutura de projeto

Uso:
    python check_steering.py
"""

import os
import re
import subprocess
from typing import List, Tuple


# ============================================================================
# CONFIGURAÇÃO - Adapte para seu projeto
# ============================================================================

# Diretório raiz do steering (normativo curto)
STEERING_SUBDIR = "steering"

# Diretório de documentação completa
DOCS_SUBDIR = "docs"

# Subdiretório de documentação legacy (avisar mas não quebrar)
LEGACY_SUBDIR = "docs/legacy"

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
        # Fallback: subir níveis até encontrar .git
        current = os.path.dirname(__file__)
        for _ in range(10):
            if os.path.isdir(os.path.join(current, ".git")):
                return current
            parent = os.path.dirname(current)
            if parent == current:
                break
            current = parent
        # Último fallback: usar diretório atual
        return os.getcwd()


ROOT = git_repo_root()
STEERING_DIR = os.path.join(ROOT, STEERING_SUBDIR)
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def iter_md_files(base_dir: str) -> List[str]:
    """Itera todos os arquivos .md em um diretório."""
    out: List[str] = []
    if not os.path.isdir(base_dir):
        return out
    
    for dirpath, _dirnames, filenames in os.walk(base_dir):
        for fn in filenames:
            if fn.lower().endswith(".md"):
                out.append(os.path.join(dirpath, fn))
    return out


def is_external_link(target: str) -> bool:
    """Verifica se um link é externo (http/https/mailto)."""
    t = target.strip()
    return t.startswith("http://") or t.startswith("https://") or t.startswith("mailto:")


def normalize_target(raw: str) -> str:
    """Normaliza um target de link removendo títulos e fragmentos."""
    t = raw.strip()
    # Remove optional title after whitespace: (path "title")
    if " " in t:
        t = t.split(" ", 1)[0].strip()
    # Drop hash fragment
    if "#" in t:
        t = t.split("#", 1)[0]
    return t


def resolve_to_repo_root(path_like: str) -> str:
    """Resolve um path relativo ou absoluto para o root do repo."""
    t = path_like.replace("\\", "/")

    # Treat absolute-from-repo references as rooted in repo
    if t.startswith("/"):
        t = t.lstrip("/")

    return os.path.abspath(os.path.join(ROOT, t))


def main() -> int:
    """Função principal de validação."""
    if not os.path.isdir(STEERING_DIR):
        print(f"AVISO: diretório steering não encontrado: {STEERING_DIR}")
        print(f"       Configure STEERING_SUBDIR se necessário")
        return 0  # Não é erro, pode não ter steering

    md_files = iter_md_files(STEERING_DIR)
    if not md_files:
        print(f"OK: nenhum arquivo .md encontrado em {STEERING_DIR}")
        return 0

    broken: List[Tuple[str, str]] = []
    legacy_refs: List[Tuple[str, str]] = []

    for abs_path in md_files:
        rel = os.path.relpath(abs_path, ROOT).replace("\\", "/")
        with open(abs_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()

        for raw in LINK_RE.findall(content):
            if is_external_link(raw):
                continue

            target = normalize_target(raw)
            if not target:
                continue

            # Validar apenas referências locais de documentação
            target_norm = target.replace("\\", "/")
            
            # Verifica se é referência a docs
            if (target_norm.startswith(f"{DOCS_SUBDIR}/") or 
                target_norm.startswith(f"./{DOCS_SUBDIR}/") or 
                target_norm.startswith(f"../{DOCS_SUBDIR}/")):
                
                resolved = resolve_to_repo_root(target_norm)
                
                # Avisar sobre referências a legacy
                if target_norm.startswith(f"{LEGACY_SUBDIR}/"):
                    legacy_refs.append((rel, target_norm))
                
                # Verificar se arquivo existe
                if not os.path.exists(resolved):
                    broken.append((rel, target_norm))

    # Relatório
    if legacy_refs:
        print(f"AVISO: {len(legacy_refs)} referência(s) a {LEGACY_SUBDIR}:")
        for rel, target in legacy_refs:
            print(f"  - {rel} -> {target}")
        print()

    if broken:
        print(f"ERRO: {len(broken)} link(s) quebrado(s) no steering:")
        for rel, target in broken:
            print(f"  - {rel} -> {target}")
        return 1

    print(f"✓ OK: steering validado ({len(md_files)} arquivo(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

