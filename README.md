# Sistema de Almoxarifado — IFPI Pedro II

Este é o projeto da atividade prática de laboratório.

## Integrantes da Equipe
- Layane Santos Brandão
- Yohane Santos Brandão
- Amanda Ferreira Dasmacena
- Maria Iasmim Lima Amaral

## Como rodar o projeto (Passo a Passo)

1. Crie e ative o ambiente virtual:
   python -m venv venv
   venv\Scripts\activate

2. Instale as dependências:
   pip install django

3. Rode as migrações para criar o banco de dados:
   python manage.py makemigrations
   python manage.py migrate

4. Popule o banco com os dados fictícios:
   python manage.py seed

5. Inicie o servidor:
   python manage.py runserver
   Acesse no navegador: http://127.0.0.1:8000/

## Contas Fictícias para Teste
- Gerente: gerente / gerente123
- Solicitante 1: joao / senha123
- Solicitante 2: ana / senha123
