from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password
from estoque.models import Setor, Perfil, Material


class Command(BaseCommand):
    help = 'Popula dados fictícios do almoxarifado'

    def handle(self, *args, **kwargs):
        lab, _ = Setor.objects.get_or_create(nome='Laboratório de Informática')
        adm, _ = Setor.objects.get_or_create(nome='Administração')

        gerente, _ = User.objects.get_or_create(
            username='gerente',
            defaults={'first_name': 'Maria Gerente', 'password': make_password('gerente123')}
        )
        Perfil.objects.get_or_create(usuario=gerente, defaults={'papel': Perfil.GERENTE})

        for uname, nome, setor in [
            ('joao', 'João Solicitante', lab),
            ('ana', 'Ana Solicitante', adm),
        ]:
            u, _ = User.objects.get_or_create(
                username=uname,
                defaults={'first_name': nome, 'password': make_password('senha123')}
            )
            Perfil.objects.get_or_create(
                usuario=u, defaults={'papel': Perfil.SOLICITANTE, 'setor': setor}
            )

        Material.objects.get_or_create(codigo='A4-001', defaults={
            'nome': 'Resma de papel A4', 'categoria': 'Papelaria',
            'unidade_medida': 'resma', 'saldo': 0})
        Material.objects.get_or_create(codigo='CAN-001', defaults={
            'nome': 'Caneta esferográfica azul', 'categoria': 'Papelaria',
            'unidade_medida': 'un', 'saldo': 5})
        Material.objects.get_or_create(codigo='TON-001', defaults={
            'nome': 'Toner impressora', 'categoria': 'Informática',
            'unidade_medida': 'un', 'saldo': 0})

        self.stdout.write(self.style.SUCCESS('Dados fictícios criados com sucesso!'))