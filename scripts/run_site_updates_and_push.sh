#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOG_DIR="${REPO_ROOT}/logs/site_updates"
RUN_STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
RUN_LOG="${LOG_DIR}/run_${RUN_STAMP}.log"
RUN_LOCK="${LOG_DIR}/run.lock"

RUN_CLIMATE="${RUN_CLIMATE:-1}"
RUN_GEFS="${RUN_GEFS:-1}"
RUN_NWS="${RUN_NWS:-1}"
RUN_QDESN="${RUN_QDESN:-0}"
CLIMATE_TIMEOUT_SEC="${CLIMATE_TIMEOUT_SEC:-1800}"
GEFS_TIMEOUT_SEC="${GEFS_TIMEOUT_SEC:-7200}"

ALLOW_DIRTY="${ALLOW_DIRTY:-0}"
ALLOW_STALE_ON_ERROR="${ALLOW_STALE_ON_ERROR:-0}"

TRACKED=(
  "assets/data/forecasts/gefs_big_trees_latest.json"
  "assets/data/forecasts/big_trees_latest.json"
  "assets/data/forecasts/big_trees_qdesn_latest.json"
  "prism_precipitation_santa_cruz_1987_2023.csv"
  "soil_moisture_data/soil_moisture_big_trees_daily_avg_1987_2023.csv"
  "soil_moisture_data/nwm_soil_moisture_big_trees_daily_1987_present.csv"
  "soil_moisture_data/nwm_soil_moisture_big_trees_daily_1987_present.meta.json"
  "climate_series_status.csv"
  "climate_daily_ppt_soil.csv"
)

RSCRIPT_BIN="${RSCRIPT_BIN:-Rscript}"
select_python_bin() {
  local candidate resolved
  for candidate in "${PYTHON_BIN:-}" python3.12 python3.11 python3.10 python3.9 "${HOME}/python39/bin/python3" python3 /usr/bin/python3; do
    [[ -n "${candidate}" ]] || continue
    if [[ "${candidate}" = /* ]]; then
      [[ -x "${candidate}" ]] || continue
      resolved="${candidate}"
    else
      resolved="$(command -v "${candidate}" 2>/dev/null || true)"
      [[ -n "${resolved}" ]] || continue
    fi
    if "${resolved}" - <<'PY' >/dev/null 2>&1
import sys
if sys.version_info < (3, 9):
    raise SystemExit(1)
import pandas  # noqa: F401
PY
    then
      printf '%s\n' "${resolved}"
      return 0
    fi
  done
  return 1
}

if ! PYTHON_BIN="$(select_python_bin)"; then
  echo "[ERROR] No compatible Python >= 3.9 with pandas found for site updates."
  exit 1
fi
export PYTHON_BIN

mkdir -p "${LOG_DIR}"

log() { echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] $*"; }

if [[ "${RUN_GEFS}" == "1" ]]; then
  if [[ ! "${GEFS_TIMEOUT_SEC}" =~ ^[1-9][0-9]*$ ]]; then
    log "[ERROR] GEFS_TIMEOUT_SEC must be a positive integer."
    exit 1
  fi
  if ! command -v timeout >/dev/null; then
    log "[ERROR] GNU timeout is required to bound the local GEFS updater."
    exit 1
  fi
fi

cd "${REPO_ROOT}"

exec 9>"${RUN_LOCK}"
if ! flock -n 9; then
  log "[INFO] Another site update is already running; skipping."
  exit 0
fi

PREFLIGHT_STASHED=0
if [[ "${ALLOW_DIRTY}" != "1" ]]; then
  declare -A generated_paths=()
  for path in "${TRACKED[@]}"; do
    generated_paths["${path}"]=1
  done

  mapfile -t changed_paths < <(
    {
      git diff --name-only
      git diff --cached --name-only
      git ls-files --others --exclude-standard
    } | sort -u
  )
  unrelated_paths=()
  generated_dirty=0
  for path in "${changed_paths[@]}"; do
    [[ -n "${path}" ]] || continue
    if [[ -v "generated_paths[${path}]" ]]; then
      generated_dirty=1
    else
      unrelated_paths+=("${path}")
    fi
  done
  if [[ "${#unrelated_paths[@]}" -gt 0 ]]; then
    log "[ERROR] Working tree contains non-generated changes: ${unrelated_paths[*]}"
    log "[ERROR] Commit or preserve them before automated updates, or set ALLOW_DIRTY=1."
    exit 1
  fi
  if [[ "${generated_dirty}" == "1" ]]; then
    log "[INFO] Temporarily stashing generated data updates before rebasing."
    git stash push -m "site-update generated-data preflight" -- "${TRACKED[@]}" >>"${RUN_LOG}" 2>&1
    PREFLIGHT_STASHED=1
  fi
fi

log "[INFO] Syncing with origin/main..."
git fetch origin main >>"${RUN_LOG}" 2>&1 || true
if ! git rebase origin/main >>"${RUN_LOG}" 2>&1; then
  log "[ERROR] Rebase failed. Check ${RUN_LOG}"
  exit 1
fi

if [[ "${PREFLIGHT_STASHED}" == "1" ]]; then
  if ! git stash pop >>"${RUN_LOG}" 2>&1; then
    log "[ERROR] Could not restore generated data after rebasing. Check ${RUN_LOG}"
    exit 1
  fi
fi

overall_rc=0

if [[ "${RUN_CLIMATE}" == "1" ]]; then
  log "[INFO] Running climate updates..."
  if command -v timeout >/dev/null && [[ "${CLIMATE_TIMEOUT_SEC}" -gt 0 ]]; then
    if ! timeout "${CLIMATE_TIMEOUT_SEC}" "${REPO_ROOT}/scripts/run_climate_updates_cron.sh" >>"${RUN_LOG}" 2>&1; then
      log "[WARN] Climate update failed or timed out (see log). Continuing."
      overall_rc=1
    fi
  else
    if ! "${REPO_ROOT}/scripts/run_climate_updates_cron.sh" >>"${RUN_LOG}" 2>&1; then
      log "[WARN] Climate update failed (see log). Continuing."
      overall_rc=1
    fi
  fi
fi

if [[ "${RUN_GEFS}" == "1" ]]; then
  log "[INFO] Running GEFS forecast update..."
  if ! timeout --kill-after=30s "${GEFS_TIMEOUT_SEC}" \
    env GEFS_FORECAST_ALLOW_STALE_ON_ERROR="${ALLOW_STALE_ON_ERROR}" \
    "${REPO_ROOT}/scripts/update_big_trees_gefs_forecast.sh" >>"${RUN_LOG}" 2>&1; then
    log "[WARN] GEFS update failed or exceeded ${GEFS_TIMEOUT_SEC}s (see log). Continuing."
    overall_rc=1
  fi
fi

if [[ "${RUN_NWS}" == "1" ]]; then
  log "[INFO] Running NWS/NWM forecast update..."
  if ! BIG_TREES_FORECAST_ALLOW_STALE_ON_ERROR="${ALLOW_STALE_ON_ERROR}" \
    "${REPO_ROOT}/scripts/update_big_trees_forecast.sh" >>"${RUN_LOG}" 2>&1; then
    log "[WARN] NWS/NWM update failed (see log). Continuing."
    overall_rc=1
  fi
fi

if [[ "${RUN_QDESN}" == "1" ]]; then
  log "[INFO] Running QDESN overlay update..."
  if ! BIG_TREES_QDESN_ALLOW_STALE_ON_ERROR="${ALLOW_STALE_ON_ERROR}" \
    "${REPO_ROOT}/scripts/update_big_trees_qdesn_fit.sh" >>"${RUN_LOG}" 2>&1; then
    log "[WARN] QDESN update failed (see log). Continuing."
    overall_rc=1
  fi
fi

if [[ "${RUN_NWS}" == "1" && -f "${REPO_ROOT}/assets/data/forecasts/big_trees_latest.json" ]]; then
  if ! "${PYTHON_BIN}" "${REPO_ROOT}/scripts/check_forecast_assets.py" \
    --streamflow "${REPO_ROOT}/assets/data/forecasts/big_trees_latest.json" \
    --max-age-hours 36 >>"${RUN_LOG}" 2>&1; then
    log "[WARN] NWS/NWM forecast asset freshness check failed."
    overall_rc=1
  fi
fi

if [[ "${RUN_GEFS}" == "1" && -f "${REPO_ROOT}/assets/data/forecasts/gefs_big_trees_latest.json" ]]; then
  if ! "${PYTHON_BIN}" "${REPO_ROOT}/scripts/check_forecast_assets.py" \
    --gefs "${REPO_ROOT}/assets/data/forecasts/gefs_big_trees_latest.json" \
    --max-age-hours 36 \
    --require-observed-retrospective >>"${RUN_LOG}" 2>&1; then
    log "[WARN] GEFS forecast asset freshness check failed."
    overall_rc=1
  fi
fi

if [[ "${RUN_CLIMATE}" == "1" ]]; then
  if ! "${PYTHON_BIN}" "${REPO_ROOT}/scripts/check_climate_assets.py" \
    --target-date "$(date -u +%Y-%m-%d)" \
    --window-days 20 \
    --max-ppt-lag-days 7 \
    --max-soil-lag-days 10 \
    --min-window-coverage 0.5 >>"${RUN_LOG}" 2>&1; then
    log "[WARN] Climate asset freshness or coverage check failed."
    overall_rc=1
  fi
fi

if [[ "${overall_rc}" -ne 0 ]]; then
  log "[ERROR] One or more update steps failed; refusing to commit a partial site data refresh."
  exit "${overall_rc}"
fi

git add -- "${TRACKED[@]}" >>"${RUN_LOG}" 2>&1 || true

if git diff --cached --quiet; then
  log "[INFO] No tracked updates to commit."
  exit "${overall_rc}"
fi

commit_msg="chore: automated site data refresh ($(date -u +%Y-%m-%d))"
git commit -m "${commit_msg}" >>"${RUN_LOG}" 2>&1

if ! git rebase origin/main >>"${RUN_LOG}" 2>&1; then
  log "[ERROR] Rebase failed after commit. Check ${RUN_LOG}"
  exit 1
fi

if ! git push >>"${RUN_LOG}" 2>&1; then
  log "[ERROR] Push failed. Check ${RUN_LOG}"
  exit 1
fi

log "[OK] Updates pushed successfully."
exit "${overall_rc}"
