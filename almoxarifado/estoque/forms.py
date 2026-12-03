from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password
from .models import Material, Solicitacao, Perfil, Setor


class MaterialForm(forms.ModelForm):
    class Meta:
        model = Material
        fields = ['codigo', 'nome', 'categoria', 'unidade_medida']


class EntradaForm(forms.Form):
    quantidade = forms.IntegerField(min_value=1, label='Quantidade (positiva)')


class SolicitacaoForm(forms.ModelForm):
    class Meta:
        model = Solicitacao
        fields = ['material', 'quantidade', 'justificativa']
        widgets = {'justificativa': forms.Textarea(attrs={'rows': 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtra o dropdown para mostrar APENAS materiais com saldo > 0
        self.fields['material'].queryset = Material.objects.filter(saldo__gt=0)
        self.fields['material'].empty_label = "Selecione um material disponível..."

    def clean_material(self):
        material = self.cleaned_data.get('material')
        if material and material.saldo <= 0:
            raise forms.ValidationError("Este material está sem estoque e não pode ser solicitado no momento.")
        return material

    def clean_quantidade(self):
        q = self.cleaned_data['quantidade']
        if q <= 0:
            raise forms.ValidationError("A quantidade deve ser positiva.")
        return q


class SolicitanteForm(forms.Form):
    nome = forms.CharField(max_length=150, label='Nome')
    username = forms.CharField(max_length=150, label='Usuário')
    setor = forms.ModelChoiceField(queryset=Setor.objects.all(), label='Setor de lotação')
    senha = forms.CharField(widget=forms.PasswordInput, min_length=6, label='Senha')

    def clean_username(self):
        u = self.cleaned_data['username']
        if User.objects.filter(username=u).exists():
            raise forms.ValidationError("Usuário já existe.")
        return u

    def save(self):
        data = self.cleaned_data
        user = User.objects.create(
            username=data['username'],
            first_name=data['nome'],
            password=make_password(data['senha']),
        )
        Perfil.objects.create(usuario=user, papel=Perfil.SOLICITANTE, setor=data['setor'])
        return user


class RecusarForm(forms.Form):
    motivo = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), label='Motivo da recusa')