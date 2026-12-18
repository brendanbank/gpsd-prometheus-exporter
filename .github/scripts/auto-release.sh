#!/usr/bin/env bash
# Cut a patch release for Dependabot updates merged since the last tag.
#
# Bumps __version__/__updated__ in gpsd_exporter.py, prepends an entry to
# RELEASE_NOTES.md, then (unless DRY_RUN=1) creates the commit and an
# annotated tag through the GitHub API. Commits made through the API with a
# GitHub App token are signed by GitHub, and the tag push it causes
# triggers docker-publish.yml and release-notes.yml.
#
# Env: LAST_TAG (e.g. v1.1.21), HEAD_SHA (the commit the plan vetted),
#      GITHUB_REPOSITORY, GH_TOKEN (App token), DRY_RUN=1 to stop after the
#      file edits.
set -euo pipefail

: "${LAST_TAG:?}" "${HEAD_SHA:?}"
TODAY=$(date -u +%Y-%m-%d)

CURRENT=$(sed -n 's/^__version__ = "\(.*\)"$/\1/p' gpsd_exporter.py)
if [ "v$CURRENT" != "$LAST_TAG" ]; then
  echo "__version__ ($CURRENT) does not match $LAST_TAG; release manually" >&2
  exit 1
fi
IFS=. read -r MAJOR MINOR PATCH <<<"$CURRENT"
NEXT="$MAJOR.$MINOR.$((PATCH + 1))"
TAG="v$NEXT"
if git rev-parse -q --verify "refs/tags/$TAG" >/dev/null; then
  echo "$TAG already exists" >&2
  exit 1
fi
echo "Releasing $TAG (was $LAST_TAG)"

sed -i.bak -e "s/^__version__ = \".*\"$/__version__ = \"$NEXT\"/" \
           -e "s/^__updated__ = '.*'$/__updated__ = '$TODAY'/" gpsd_exporter.py
rm -f gpsd_exporter.py.bak
grep -q "^__version__ = \"$NEXT\"$" gpsd_exporter.py
grep -q "^__updated__ = '$TODAY'$" gpsd_exporter.py

{
  echo '----------------------------------------'
  echo "## What's New in $NEXT"
  echo
  echo "Automated release of dependency updates merged by Dependabot."
  echo
  echo "### Changes since $LAST_TAG"
  echo
  git log --format='- %s' "$LAST_TAG..$HEAD_SHA"
  echo
  echo '### Docker Image'
  echo
  echo '```bash'
  echo "ghcr.io/${GITHUB_REPOSITORY:-brendanbank/gpsd-prometheus-exporter}:$NEXT"
  echo '```'
  echo
  cat RELEASE_NOTES.md
} > RELEASE_NOTES.md.new
mv RELEASE_NOTES.md.new RELEASE_NOTES.md

if [ "${DRY_RUN:-}" = "1" ]; then
  git --no-pager diff --stat
  echo "DRY_RUN: not committing"
  exit 0
fi

: "${GITHUB_REPOSITORY:?}" "${GH_TOKEN:?}"
API="repos/$GITHUB_REPOSITORY/git"

tree_entry() {  # path -> JSON tree entry with a freshly uploaded blob
  local path=$1 mode sha
  mode=$(git ls-files -s -- "$path" | cut -d' ' -f1)
  sha=$(jq -n --rawfile c "$path" '{content: $c, encoding: "utf-8"}' \
        | gh api "$API/blobs" --input - --jq .sha)
  jq -n --arg p "$path" --arg m "$mode" --arg s "$sha" \
        '{path: $p, mode: $m, type: "blob", sha: $s}'
}

BASE_TREE=$(git rev-parse "$HEAD_SHA^{tree}")
TREE=$(jq -n --arg b "$BASE_TREE" \
         --argjson e1 "$(tree_entry gpsd_exporter.py)" \
         --argjson e2 "$(tree_entry RELEASE_NOTES.md)" \
         '{base_tree: $b, tree: [$e1, $e2]}' \
       | gh api "$API/trees" --input - --jq .sha)

COMMIT=$(jq -n --arg t "$TREE" --arg p "$HEAD_SHA" --arg m "Bump version to $TAG" \
           '{message: $m, tree: $t, parents: [$p]}' \
         | gh api "$API/commits" --input - --jq .sha)

# Fast-forward only: if master moved since the plan ran, this fails and
# tomorrow's run looks again.
gh api -X PATCH "$API/refs/heads/master" -f sha="$COMMIT" -F force=false >/dev/null

TAG_OBJ=$(jq -n --arg t "$TAG" --arg o "$COMMIT" \
            --arg m "$TAG: automated release of Dependabot updates" \
            '{tag: $t, message: $m, object: $o, type: "commit"}' \
          | gh api "$API/tags" --input - --jq .sha)
gh api "$API/refs" -f ref="refs/tags/$TAG" -f sha="$TAG_OBJ" >/dev/null

echo "Released $TAG at $COMMIT"
echo "### Released $TAG" >> "${GITHUB_STEP_SUMMARY:-/dev/null}"
