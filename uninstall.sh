#!/usr/bin/env bash
# Desinstalador do AI Real Estate Brasil para Claude Code.
# Remove a skill principal, as sub-skills realestate-* e os agentes
# realestate-*.md dos diretórios do Claude Code.
set -euo pipefail

SKILLS_DIR="${HOME}/.claude/skills"
AGENTS_DIR="${HOME}/.claude/agents"

ok()   { printf '\033[0;32m[ok]\033[0m %s\n' "$1"; }
warn() { printf '\033[1;33m[aviso]\033[0m %s\n' "$1"; }

echo ""
echo "Desinstalador do AI Real Estate Brasil"
echo "======================================"
echo ""
echo "Será removido:"
echo "  - ${SKILLS_DIR}/realestate"
echo "  - ${SKILLS_DIR}/realestate-*/ (todas as sub-skills)"
echo "  - ${AGENTS_DIR}/realestate-*.md (todos os agentes)"
echo ""

read -r -p "Tem certeza que quer desinstalar? (s/n): " RESP
echo ""
case "${RESP}" in
  s|S|sim|SIM|y|Y|yes|YES) ;;
  *) echo "Desinstalação cancelada."; exit 0 ;;
esac

if [ -d "${SKILLS_DIR}/realestate" ]; then
  rm -rf "${SKILLS_DIR}/realestate"
  ok "Skill principal removida"
fi

for dir in "${SKILLS_DIR}"/realestate-*/; do
  [ -d "${dir}" ] || continue
  rm -rf "${dir}"
  ok "Removido: $(basename "${dir}")"
done

for file in "${AGENTS_DIR}"/realestate-*.md; do
  [ -f "${file}" ] || continue
  rm -f "${file}"
  ok "Removido: $(basename "${file}")"
done

echo ""
echo "Desinstalação concluída."
echo "As dependências Python não foram removidas."
echo "Para removê-las, rode: pip uninstall reportlab beautifulsoup4 requests"
echo ""
