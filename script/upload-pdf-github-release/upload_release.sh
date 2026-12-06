#!/bin/bash
set -euo pipefail

if [[ -z "${GH_TOKEN:-}" ]] && command -v gh >/dev/null 2>&1; then
    GH_TOKEN=$(gh auth token 2>/dev/null || true)
fi
: "${GH_TOKEN:?GH_TOKEN is required (set it or run gh auth login)}"
: "${REPO_OWNER:?REPO_OWNER is required}"
: "${REPO_NAME:?REPO_NAME is required}"
: "${RELEASE_ID:?RELEASE_ID is required}"
: "${ASSET_NAME:?ASSET_NAME is required}"

pdf_path=${MLC_PDF_FILE_PATH:-$ASSET_NAME}
if [[ ! -s "$pdf_path" ]]; then
    printf 'PDF not found or empty: %s\n' "$pdf_path" >&2
    exit 1
fi

pdf_name=${pdf_path##*/}
asset_stem=${ASSET_NAME%.pdf}
if [[ "$pdf_name" == *_with_answers*.pdf ]]; then
    asset_stem=${asset_stem}_with_answers
fi
if [[ "$pdf_name" == *_no-notes*.pdf ]]; then
    asset_stem=${asset_stem}_no-notes
fi
if [[ "$pdf_name" == *_per-question*.pdf ]]; then
    asset_stem=${asset_stem}_per-question
fi
ASSET_NAME=${asset_stem}.pdf

api="https://api.github.com/repos/$REPO_OWNER/$REPO_NAME"
assets=$(curl --fail --silent --show-error --location \
    -H "Authorization: Bearer $GH_TOKEN" \
    "$api/releases/$RELEASE_ID/assets?per_page=100")
asset_id=$(jq -er --arg name "$ASSET_NAME" 'if type == "array" then ([.[] | select(.name == $name) | .id] | first // "") else error("Invalid asset list") end' <<< "$assets")

if [[ -n "$asset_id" ]]; then
    curl --fail --silent --show-error --location -X DELETE \
        -H "Authorization: Bearer $GH_TOKEN" "$api/releases/assets/$asset_id"
fi

asset_name_encoded=$(jq -rn --arg name "$ASSET_NAME" '$name | @uri')
curl --fail --silent --show-error --location -X POST \
    -H "Authorization: Bearer $GH_TOKEN" \
    -H 'Content-Type: application/pdf' \
    --data-binary "@$pdf_path" \
    "https://uploads.github.com/repos/$REPO_OWNER/$REPO_NAME/releases/$RELEASE_ID/assets?name=$asset_name_encoded"
