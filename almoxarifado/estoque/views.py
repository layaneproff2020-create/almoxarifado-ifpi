from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
from django.db.models import Q
from django.contrib.auth.views import LoginView
from django.urls import reverse_lazy
from .models import Material, Solicitacao, Entrada, Movimentacao, Perfil
from .decorators import gerente_required
from .forms import (
    MaterialForm, EntradaForm, SolicitacaoForm, SolicitanteForm, RecusarForm
)

class CustomLoginView(LoginView):
    template_name = 'estoque/login.html'
    redirect_authenticated_user = True

    def get_success_url(self):
        user = self.request.user
        # Se for gerente, vai para os pedidos pendentes (tela de gerente)
        if hasattr(user, 'perfil') and user.perfil.papel == Perfil.GERENTE:
            return reverse_lazy('pedidos_pendentes')
        # Se for solicitante, vai para o catálogo
        return reverse_lazy('catalogo')

@login_required
def catalogo(request):
    q = request.GET.get('q', '').strip()
    materiais = Material.objects.all().order_by('nome')
    if q:
        materiais = materiais.filter(Q(nome__icontains=q) | Q(codigo__icontains=q))
    return render(request, 'estoque/catalogo.html', {'materiais': materiais, 'q': q})

@login_required
def criar_solicitacao(request):
    if request.user.perfil.papel != Perfil.SOLICITANTE:
        messages.error(request, "Apenas solicitantes podem enviar pedidos.")
        return redirect('catalogo')
    form = SolicitacaoForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        sol = form.save(commit=False)
        sol.solicitante = request.user
        sol.setor = request.user.perfil.setor
        sol.save()
        messages.success(request, "Pedido enviado! Aguarde a análise da gerência.")
        return redirect('meus_pedidos')
    return render(request, 'estoque/solicitar.html', {'form': form})

@login_required
def meus_pedidos(request):
    pedidos = Solicitacao.objects.filter(
        solicitante=request.user
    ).select_related('material', 'setor', 'decidido_por').order_by('-data_solicitacao')
    return render(request, 'estoque/meus_pedidos.html', {'pedidos': pedidos})

@gerente_required
def lista_materiais(request):
    return render(request, 'estoque/materiais.html', {'materiais': Material.objects.all()})

@gerente_required
def material_form(request, pk=None):
    instance = get_object_or_404(Material, pk=pk) if pk else None
    form = MaterialForm(request.POST or None, instance=instance)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Material salvo.")
        return redirect('lista_materiais')
    return render(request, 'estoque/material_form.html', {'form': form, 'instance': instance})

@gerente_required
@transaction.atomic
def registrar_entrada(request, pk):
    material = get_object_or_404(Material, pk=pk)
    form = EntradaForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        qtd = form.cleaned_data['quantidade']
        Entrada.objects.create(material=material, quantidade=qtd, responsavel=request.user)
        material.saldo += qtd
        material.save(update_fields=['saldo'])
        Movimentacao.objects.create(
            material=material, tipo=Movimentacao.ENTRADA,
            quantidade=qtd, responsavel=request.user
        )
        messages.success(request, f"Entrada de {qtd} registrada. Saldo: {material.saldo}.")
        return redirect('lista_materiais')
    return render(request, 'estoque/entrada_form.html', {'form': form, 'material': material})

@gerente_required
def lista_solicitantes(request):
    perfis = Perfil.objects.filter(papel=Perfil.SOLICITANTE).select_related('usuario', 'setor')
    return render(request, 'estoque/solicitantes.html', {'perfis': perfis})

@gerente_required
def solicitante_form(request):
    form = SolicitanteForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Solicitante cadastrado.")
        return redirect('lista_solicitantes')
    return render(request, 'estoque/solicitante_form.html', {'form': form})

@gerente_required
def pedidos_pendentes(request):
    pedidos = Solicitacao.objects.filter(
        status=Solicitacao.PENDENTE
    ).select_related('material', 'solicitante', 'setor').order_by('data_solicitacao')
    return render(request, 'estoque/pedidos_pendentes.html', {'pedidos': pedidos})

@gerente_required
@transaction.atomic
def atender_pedido(request, pk):
    pedido = get_object_or_404(Solicitacao, pk=pk, status=Solicitacao.PENDENTE)
    material = Material.objects.select_for_update().get(pk=pedido.material_id)

    if material.saldo < pedido.quantidade:
        messages.error(
            request,
            f"Saldo insuficiente: disponível {material.saldo}, "
            f"solicitado {pedido.quantidade}. O pedido permanece pendente."
        )
        return redirect('pedidos_pendentes')

    material.saldo -= pedido.quantidade
    material.save(update_fields=['saldo'])
    pedido.status = Solicitacao.ATENDIDA
    pedido.decidido_por = request.user
    pedido.data_decisao = timezone.now()
    pedido.save()
    Movimentacao.objects.create(
        material=material, tipo=Movimentacao.SAIDA,
        quantidade=pedido.quantidade, responsavel=request.user,
        solicitacao=pedido
    )
    messages.success(
        request,
        f"Pedido #{pedido.pk} atendido. Solicitante: {pedido.solicitante.username} "
        f"(setor {pedido.setor.nome}). Saldo restante: {material.saldo}."
    )
    return redirect('pedidos_pendentes')

@gerente_required
@transaction.atomic
def recusar_pedido(request, pk):
    pedido = get_object_or_404(Solicitacao, pk=pk, status=Solicitacao.PENDENTE)
    form = RecusarForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        pedido.status = Solicitacao.RECUSADA
        pedido.motivo_recusa = form.cleaned_data['motivo']
        pedido.decidido_por = request.user
        pedido.data_decisao = timezone.now()
        pedido.save()
        messages.warning(request, f"Pedido #{pedido.pk} recusado.")
        return redirect('pedidos_pendentes')
    return render(request, 'estoque/recusar_form.html', {'form': form, 'pedido': pedido})