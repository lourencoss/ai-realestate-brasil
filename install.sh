#!/usr/bin/env bash
# Instalador do AI Real Estate Brasil para Claude Code.
# Copia a skill principal, as 14 sub-skills, os 5 agentes e os scripts
# para os diretórios do Claude Code no computador do usuário.
# Uso: rode ./install.sh dentro do repositório clonado.
set -euo pipefail

REPO_URL="https://github.com/lourencoss/ai-realestate-brasil.git"
CLAUDE_DIR="${HOME}/.claude"
SKILLS_DIR="${CLAUDE_DIR}/skills"
AGENTS_DIR="${CLAUDE_DIR}/agents"
DEST_DIR="${SKILLS_DIR}/realestate"

ok()    { printf '\033[0;32m[ok]\033[0m %s\n' "$1"; }
warn()  { printf '\033[1;33m[aviso]\033[0m %s\n' "$1"; }
fail()  { printf '\033[0;31m[erro]\033[0m %s\n' "$1"; exit 1; }
info()  { printf '\033[0;34m[info]\033[0m %s\n' "$1"; }

echo ""
echo "AI Real Estate Brasil, instalador"
echo "================================="
echo ""

# Descobre de onde está sendo instalado.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd)"
SRC_DIR=""

if [ -f "${SCRIPT_DIR}/realestate/SKILL.md" ]; then
  SRC_DIR="${SCRIPT_DIR}"
  info "Instalando a partir do diretório local: ${SRC_DIR}"
else
  command -v git >/dev/null 2>&1 || fail "Git não encontrado. Instale o Git e rode de novo."
  TMP_DIR="$(mktemp -d)"
  trap 'rm -rf "${TMP_DIR}"' EXIT
  info "Baixando o repositório ${REPO_URL}..."
  git clone --depth 1 "${REPO_URL}" "${TMP_DIR}/repo" \
    || fail "Não foi possível clonar o repositório. Confira a conexão."
  SRC_DIR="${TMP_DIR}/repo"
fi

# Pré-requisitos.
command -v python3 >/dev/null 2>&1 || fail "Python 3.8 ou superior é obrigatório e não foi encontrado."
PY_VER="$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
info "Python encontrado: ${PY_VER}"

if python3 -c "import reportlab" 2>/dev/null; then
  ok "reportlab já instalado"
else
  warn "reportlab não encontrado, tentando instalar com pip..."
  if python3 -m pip install -r "${SRC_DIR}/requirements.txt" --quiet 2>/dev/null; then
    ok "Dependências Python instaladas"
  else
    warn "Não consegui instalar as dependências sozinho."
    echo "  Rode manualmente: python3 -m pip install reportlab beautifulsoup4 requests"
    echo "  Sem o reportlab, a geração de PDF não funciona."
  fi
fi

if command -v claude >/dev/null 2>&1; then
  ok "Claude Code CLI encontrado"
else
  warn "Claude Code CLI não encontrado no PATH."
  echo "  A ferramenta precisa do Claude Code para funcionar."
  echo "  Instale com: npm install -g @anthropic-ai/claude-code"
fi

# Cria diretórios e copia os arquivos.
mkdir -p "${SKILLS_DIR}" "${AGENTS_DIR}" "${DEST_DIR}" "${DEST_DIR}/scripts"

info "Instalando a skill principal..."
cp -r "${SRC_DIR}/realestate/"* "${DEST_DIR}/"
ok "Skill principal instalada em ${DEST_DIR}/"

info "Instalando as sub-skills..."
COUNT_SKILLS=0
for dir in "${SRC_DIR}/skills/"*/; do
  [ -d "${dir}" ] || continue
  name="$(basename "${dir}")"
  mkdir -p "${SKILLS_DIR}/${name}"
  cp -r "${dir}"* "${SKILLS_DIR}/${name}/"
  COUNT_SKILLS=$((COUNT_SKILLS + 1))
  ok "  ${name}"
done
echo "  Total: ${COUNT_SKILLS} sub-skills"

info "Instalando os agentes..."
COUNT_AGENTS=0
for file in "${SRC_DIR}/agents/"*.md; do
  [ -f "${file}" ] || continue
  cp "${file}" "${AGENTS_DIR}/"
  COUNT_AGENTS=$((COUNT_AGENTS + 1))
  ok "  $(basename "${file}")"
done
echo "  Total: ${COUNT_AGENTS} agentes"

if [ -d "${SRC_DIR}/scripts" ]; then
  cp -r "${SRC_DIR}/scripts/"* "${DEST_DIR}/scripts/" 2>/dev/null || true
fi

# Verificação final.
echo ""
info "Verificando a instalação..."
ALL_OK=true
[ -f "${DEST_DIR}/SKILL.md" ] && ok "Arquivo da skill principal" || { fail "Arquivo da skill principal não encontrado após a cópia."; }
[ -d "${SKILLS_DIR}/realestate-analyze" ] && ok "Diretório de sub-skills" || { warn "Sub-skills não encontradas"; ALL_OK=false; }
[ -f "${DEST_DIR}/scripts/generate_relatorio_pdf.py" ] && ok "Gerador de PDF" || { warn "Gerador de PDF não encontrado"; ALL_OK=false; }
python3 -c "import reportlab" 2>/dev/null && ok "reportlab disponível para gerar PDF" || warn "reportlab indisponível, o PDF não vai funcionar até instalar"

echo ""
echo "================================="
if [ "${ALL_OK}" = true ]; then
  echo "Instalação concluída."
else
  echo "Instalação concluída com avisos, veja acima."
fi
echo "================================="
echo ""
echo "Para começar, abra o Claude Code e tente:"
echo ""
echo "  /realestate analyze Rua Tibúrcio Cavalcante, 1000, Meireles, Fortaleza, CE"
echo "  /realestate quick Rua Tibúrcio Cavalcante, 1000, Meireles, Fortaleza, CE"
echo "  /realestate invest Rua Tibúrcio Cavalcante, 1000, Meireles, Fortaleza, CE"
echo ""
echo "Documentação: https://github.com/lourencoss/ai-realestate-brasil"
echo ""
