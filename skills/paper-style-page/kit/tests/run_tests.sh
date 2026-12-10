#!/bin/bash
# Self-test for the layout checker: the bad page must FAIL, the template must PASS, and the static lint must be clean on the template.
# Needs: npm install (esbuild, react, react-dom), python playwright, and a Chrome/Chromium browser.
cd "$(dirname "$0")/.."
fail=0
if python3 check_page.py tests/bad.canvas.tsx --assets sample-assets --name bad >/dev/null 2>&1; then echo "FAIL: bad page passed"; fail=1; else echo "ok: bad page fails"; fi
if python3 check_page.py template.canvas.tsx --assets sample-assets --name tpl >/dev/null 2>&1; then echo "ok: template passes"; else echo "FAIL: template failed"; fail=1; fi
if python3 lint_page.py template.canvas.tsx | grep -q "^WARN"; then echo "FAIL: lint warns on the template"; python3 lint_page.py template.canvas.tsx; fail=1; else echo "ok: lint clean on template"; fi
exit $fail
