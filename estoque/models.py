from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator


class Setor(models.Model):
    nome = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nome


class Perfil(models.Model):
    GERENTE = 'GERENTE'
    SOLICITANTE = 'SOLICITANTE'
    PAPEIS = [(GERENTE, 'Gerência'), (SOLICITANTE, 'Solicitante')]

    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    papel = models.CharField(max_length=20, choices=PAPEIS, default=SOLICITANTE)
    setor = models.ForeignKey(Setor, on_delete=models.PROTECT, null=True, blank=True)

    def __str__(self):
        return f"{self.usuario.username} ({self.get_papel_display()})"


class Material(models.Model):
    codigo = models.CharField(max_length=30, unique=True)
    nome = models.CharField(max_length=120)
    categoria = models.CharField(max_length=80)
    unidade_medida = models.CharField(max_length=20)
    saldo = models.IntegerField(default=0, validators=[MinValueValidator(0)])

    def __str__(self):
        return f"{self.codigo} — {self.nome}"

    @property
    def disponivel(self):
        return self.saldo > 0


class Entrada(models.Model):
    material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name='entradas')
    quantidade = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    data = models.DateTimeField(auto_now_add=True)
    responsavel = models.ForeignKey(User, on_delete=models.PROTECT)

    def __str__(self):
        return f"Entrada {self.quantidade} × {self.material.nome}"


class Solicitacao(models.Model):
    PENDENTE = 'PENDENTE'
    ATENDIDA = 'ATENDIDA'
    RECUSADA = 'RECUSADA'
    STATUS = [(PENDENTE, 'Pendente'), (ATENDIDA, 'Atendida'), (RECUSADA, 'Recusada')]

    material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name='solicitacoes')
    quantidade = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    justificativa = models.TextField()
    solicitante = models.ForeignKey(User, on_delete=models.PROTECT, related_name='solicitacoes')
    setor = models.ForeignKey(Setor, on_delete=models.PROTECT)
    data_solicitacao = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS, default=PENDENTE)
    decidido_por = models.ForeignKey(User, on_delete=models.PROTECT, null=True, blank=True, related_name='decisoes')
    data_decisao = models.DateTimeField(null=True, blank=True)
    motivo_recusa = models.TextField(blank=True)

    def __str__(self):
        return f"Pedido #{self.pk} — {self.material.nome} ({self.status})"


class Movimentacao(models.Model):
    ENTRADA = 'ENTRADA'
    SAIDA = 'SAIDA'
    TIPOS = [(ENTRADA, 'Entrada'), (SAIDA, 'Saída')]

    material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name='movimentacoes')
    tipo = models.CharField(max_length=10, choices=TIPOS)
    quantidade = models.PositiveIntegerField()
    data = models.DateTimeField(auto_now_add=True)
    responsavel = models.ForeignKey(User, on_delete=models.PROTECT)
    solicitacao = models.ForeignKey(Solicitacao, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.tipo} {self.quantidade} × {self.material.nome}"