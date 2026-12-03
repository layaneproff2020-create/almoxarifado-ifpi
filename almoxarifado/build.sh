#!/usr/bin/env bash
# Sai se der erro
set -o errexit

# Instala as dependências
pip install -r requirements.txt

# Coleta os arquivos estáticos (CSS, imagens)
python manage.py collectstatic --no-input

# Roda as migrações no banco
python manage.py migrate


#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate