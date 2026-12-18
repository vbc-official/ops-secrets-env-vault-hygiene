#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="436"
SKILL_SLUG="ops-secrets-env-vault-hygiene"
REPO_URL="https://github.com/vbc-official/ops-secrets-env-vault-hygiene.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Danh mục Secrets hiện có" "Database URL, JWT Secret, API Key thanh toán/AI/Email, SSH Private Key, Webhook Secret."
  printf '  - %s: %s\n' "Kho mã nguồn Git" "Danh sách repository cần rà soát lịch sử commit bằng gitleaks hoặc trufflehog."
  printf '  - %s: %s\n' "Công cụ quản lý tập trung" "Giải pháp dự kiến (Infisical, Doppler, AWS Secrets Manager, HashiCorp Vault hoặc GitHub Environments)."
  printf '  - %s: %s\n' "Danh sách nhân sự được cấp quyền" "Ai có quyền xem/sửa biến môi trường của Dev, Staging và Production."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Báo cáo quét Gitleaks/Trufflehog toàn bộ repository (0 secrets active còn sót)."
  printf '%s\n' "2. [ ] Tệp .gitignore và .env.example chuẩn hóa trong mỗi dự án."
  printf '%s\n' "3. [ ] Kho lưu trữ Secrets tập trung (Vault/Infisical/GitHub Secrets) đã phân quyền theo môi trường."
  printf '%s\n' "4. [ ] Quy trình Key Rotation định kỳ và danh sách hành động khi thu hồi quyền nhân sự."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
