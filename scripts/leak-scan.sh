#!/usr/bin/env sh
set -eu

ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
cd "$ROOT"

HITS=0

check_pattern() {
  label="$1"
  pattern="$2"
  if grep -rnEI --exclude-dir=.git --exclude=leak-scan.sh "$pattern" .; then
    echo "leak-scan: HIT ($label)" >&2
    HITS=$((HITS + 1))
  fi
}

check_pattern "local home path" '/home/[a-zA-Z0-9._-]+/|/Users/[a-zA-Z0-9._-]+/'
check_pattern "private token prefix" '(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|cio[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})'
check_pattern "private ssh key" 'BEGIN (OPENSSH|RSA|EC|DSA) PRIVATE KEY'
check_pattern "internal project name" '\b(Loon|LOON|Portage|FileArk|Drydock|Noctua)\b'
check_pattern "restricted vocabulary" '\b(tr''ain|ba''tch|ro''und|wa''ve)\b'

if [ "$HITS" -ne 0 ]; then
  echo "leak-scan: FAILED ($HITS category hit(s))" >&2
  exit 1
fi

COUNT=$(find . -type f ! -path './.git/*' | wc -l | tr -d ' ')
echo "leak-scan: 0 hits in $COUNT files"
