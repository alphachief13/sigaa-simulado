#!/usr/bin/env bash
# Prepara o projeto no PythonAnywhere. Pode ser executado de novo para atualizar.
# Uso: bash scripts/implantar_pythonanywhere.sh [versão do Python, padrão 3.13]
set -euo pipefail

PROJETO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DOMINIO="${USER,,}.pythonanywhere.com"
WSGI="/var/www/${USER,,}_pythonanywhere_com_wsgi.py"
CHAVE="$HOME/.sigaa_simulado_chave"

if [[ ! -f "$WSGI" ]]; then
  echo "Crie primeiro o web app na aba Web (Manual configuration)." >&2
  exit 1
fi

cd "$PROJETO"
[[ -d .venv ]] || "python${1:-3.13}" -m venv .venv
.venv/bin/pip install --quiet --no-cache-dir -r requirements.txt

# A chave secreta é criada uma única vez e fica fora do repositório.
if [[ ! -s "$CHAVE" ]]; then
  (umask 077 && .venv/bin/python -c "import secrets; print(secrets.token_urlsafe(60))" > "$CHAVE")
fi

.venv/bin/python manage.py migrate --noinput
.venv/bin/python manage.py collectstatic --noinput

cat > "$WSGI" <<PY
import os
import sys
from pathlib import Path

sys.path.insert(0, "$PROJETO")
os.environ["DJANGO_HOST"] = "$DOMINIO"
os.environ["DJANGO_SECRET_KEY"] = Path("$CHAVE").read_text().strip()

from config.wsgi import application  # noqa: E402, F401
PY

echo
echo "Pronto. Na aba Web, preencha:"
echo "  Virtualenv:    $PROJETO/.venv"
echo "  Static files:  URL /static/   Directory $PROJETO/staticfiles"
echo "Depois clique em Reload e abra https://$DOMINIO"
