#!/usr/bin/env bash
# Scoped pattern review, not an accessibility or release certificate.
# Usage: gate.sh [source-dir]. Exit: 0 no REVIEW (STYLE hints possible), 1 REVIEW, 2 setup/search error.
set -u
DIR="${1:-src}"
command -v rg >/dev/null 2>&1 || { printf '%s\n' 'ripgrep (rg) is required.' >&2; exit 2; }
[ -d "$DIR" ] || { printf 'Directory not found: %s\n' "$DIR" >&2; exit 2; }

findings=0
style_notes=0
errors=0
scanned=0
globs=(-g '*.{css,scss,html,htm,tsx,jsx,ts,js,mjs,cjs,mts,cts,vue,svelte,astro,mdx}'
  -g '!**/node_modules/**' -g '!**/vendor/**' -g '!**/dist/**'
  -g '!**/build/**' -g '!**/.next/**' -g '!**/coverage/**'
  -g '!**/*.min.*' -g '!**/*.test.*' -g '!**/*.spec.*')

# An empty or ignored tree is not evidence that source was inspected.
files=$(rg --files --no-config --color never "${globs[@]}" -- "$DIR")
status=$?
if [ "$status" -gt 1 ]; then
  printf '%s\n' 'ERROR source enumeration failed.' >&2
  exit 2
fi
[ -n "$files" ] || { printf '%s\n' 'ERROR no eligible source files found.' >&2; exit 2; }

check() {
  local level="$1" name="$2" pattern="$3" out status
  shift 3
  out=$(rg --no-config --color never --no-heading -n --column --max-columns 300 \
    "${globs[@]}" "$@" -- "$pattern" "$DIR")
  status=$?
  scanned=$((scanned + 1))
  if [ "$status" -gt 1 ]; then
    printf 'ERROR  %s (ripgrep exit %s)\n' "$name" "$status" >&2
    errors=$((errors + 1))
  elif [ "$status" -eq 0 ]; then
    printf '%s %s\n%s\n' "$level" "$name" "$out"
    if [ "$level" = REVIEW ]; then
      findings=$((findings + 1))
    else
      style_notes=$((style_notes + 1))
    fi
  else
    printf 'CLEAR  %s\n' "$name"
  fi
}

check REVIEW 'Check focus replacement, clipped content and zoom restrictions' \
  "outline\\s*:\\s*(none|0)\\b|overflow-x\\s*:\\s*hidden|user-scalable\\s*=\\s*(?:no|0)\\b|maximum-scale\\s*=\\s*(?:[01](?:\\.[0-9]+)?|\\.[0-9]+)(?:[\\s,;\"']|$)" -i
check STYLE 'Color literals in CSS/JS outside common token/theme modules (review project conventions)' \
  '#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})\b' \
  -g '!**/*token*.*' -g '!**/*theme*.*' -g '!**/*.html' -g '!**/*.htm' -g '!**/*.mdx'
check STYLE 'Whole-library Lucide import (review bundle use)' \
  "import \* as \w+ from ['\"]lucide"
check STYLE 'Vague promotional copy (review context and quoted text)' \
  'revolutionar|innovativ|seamless|next-gen|cutting-edge|game-chang|world-class|supercharg|unlock|unleash|empower|elevate your|transform your business|next level|holistic|\b(индивидуальный\s+подход|команда\s+профессионалов|широкий\s+спектр\s+услуг|высокое\s+качество|лидер\s+рынка|лучшие\s+цены|быстро\s+и\s+качественно|инновационные\s+решения|от\s+идеи\s+до\s+реализации)\b' -i
check STYLE 'Broad or layout transitions (review scope and measured cost)' \
  'transition\s*:[^;]*\b(all|width|height|top|left|margin|padding)\b'
check REVIEW 'Placeholder navigation' \
  "(?:^|[[:space:]<])href\\s*=\\s*(?:\\{\\s*)?['\"]\\s*#?\\s*['\"]" -i
check STYLE 'Full-viewport height on mobile (use svh/dvh)' \
  '(?:min-|max-)?height\s*:\s*100vh'

if [ "$errors" -gt 0 ]; then
  printf 'gate.sh: %s search error(s); results incomplete.\n' "$errors" >&2
  exit 2
fi
printf 'gate.sh: %s checks, %s REVIEW, %s STYLE. Inspect context.\n' "$scanned" "$findings" "$style_notes"
if [ "$findings" -gt 0 ]; then exit 1; fi
exit 0
