#!/usr/bin/env bash
set -euo pipefail

ENV_NAME="amp-als"

if command -v micromamba >/dev/null 2>&1; then
  CONDA_CMD=(micromamba)
elif command -v mamba >/dev/null 2>&1; then
  CONDA_CMD=(mamba)
elif command -v conda >/dev/null 2>&1; then
  CONDA_CMD=(conda)
else
  echo "micromamba, mamba, or conda is required to create ${ENV_NAME}" >&2
  exit 1
fi

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "${SCRIPT_DIR}/.." && pwd)"
ENV_FILE="${SCRIPT_DIR}/environment.yml"

if "${CONDA_CMD[@]}" env list | awk 'NR > 1 {print $1}' | grep -Fxq "${ENV_NAME}"; then
  CURRENT_PYTHON="$("${CONDA_CMD[@]}" run --name "${ENV_NAME}" python -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
  if [[ "${CURRENT_PYTHON}" != "3.11" ]]; then
    # A Python minor-version migration is a clean rebuild, avoiding stale
    # binary packages that conda cannot reliably reconcile in place.
    "${CONDA_CMD[@]}" env remove --name "${ENV_NAME}"
    "${CONDA_CMD[@]}" env create --name "${ENV_NAME}" --file "${ENV_FILE}"
  else
    "${CONDA_CMD[@]}" env update --name "${ENV_NAME}" --file "${ENV_FILE}" --prune
  fi
else
  "${CONDA_CMD[@]}" env create --name "${ENV_NAME}" --file "${ENV_FILE}"
fi

ENV_PREFIX="$("${CONDA_CMD[@]}" env list | awk -v name="${ENV_NAME}" '$1 == name {print $NF}')"

# These tools are not available in a compatible form from the configured conda
# channels: the Makefile requires Mike Farah yq syntax and Babashka's `bb`.
"${CONDA_CMD[@]}" run --name "${ENV_NAME}" npm install --global json-dereference-cli
curl --fail --location --silent --show-error \
  https://github.com/mikefarah/yq/releases/latest/download/yq_linux_amd64 \
  --output "${ENV_PREFIX}/bin/yq"
chmod 755 "${ENV_PREFIX}/bin/yq"
bash <(curl --fail --location --silent --show-error https://raw.githubusercontent.com/babashka/babashka/master/install) \
  --dir "${ENV_PREFIX}/bin"

if [[ ! -d "${REPO_ROOT}/retold/.git" ]]; then
  git clone --depth 1 https://github.com/anngvu/retold.git "${REPO_ROOT}/retold"
fi
