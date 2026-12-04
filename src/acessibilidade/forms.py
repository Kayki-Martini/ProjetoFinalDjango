from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.db import models

from .models import Recurso, Solicitacao


class RecursoForm(forms.ModelForm):
    class Meta:
        model = Recurso
        fields = ['nome', 'categoria', 'descricao', 'ativo']
        widgets = {'descricao': forms.Textarea(attrs={'rows': 3})}

    def clean_nome(self):
        return self.cleaned_data['nome'].strip()


class SolicitacaoForm(forms.ModelForm):
    class Meta:
        model = Solicitacao
        fields = [
            'solicitante',
            'contato',
            'recurso',
            'data_desejada',
            'descricao',
        ]
        widgets = {
            'data_desejada': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d',
            ),
            'descricao': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, usuario=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['recurso'].queryset = Recurso.objects.filter(ativo=True)
        self.fields['recurso'].empty_label = 'Selecione um recurso ou serviço'
        if usuario and not usuario.is_staff:
            nome = usuario.get_full_name() or usuario.username
            self.fields['solicitante'].initial = nome
            self.fields['contato'].initial = usuario.email
            self.fields['solicitante'].disabled = True
            self.fields['contato'].disabled = True

    def clean(self):
        cleaned_data = super().clean()
        for campo in ('solicitante', 'contato', 'descricao'):
            valor = cleaned_data.get(campo)
            if valor is not None:
                cleaned_data[campo] = valor.strip()
                if not cleaned_data[campo]:
                    self.add_error(campo, 'Este campo não pode ficar vazio.')
        return cleaned_data


class FiltroSolicitacaoForm(forms.Form):
    solicitante = forms.CharField(
        label='Solicitante ou contato',
        max_length=120,
        required=False,
    )
    recurso = forms.ModelChoiceField(
        label='Recurso ou serviço',
        queryset=Recurso.objects.all(),
        required=False,
        empty_label='Todos os recursos',
    )
    situacao = forms.ChoiceField(
        label='Situação',
        choices=(('', 'Todas as situações'), *Solicitacao.Situacao.choices),
        required=False,
    )

    def __init__(self, *args, pode_filtrar_solicitante=True, **kwargs):
        super().__init__(*args, **kwargs)
        if not pode_filtrar_solicitante:
            self.fields.pop('solicitante')


class SituacaoSolicitacaoForm(forms.Form):
    situacao = forms.ChoiceField(label='Nova situação')

    def __init__(self, solicitacao, *args, **kwargs):
        super().__init__(*args, **kwargs)
        permitidas = solicitacao.proximas_situacoes()
        self.fields['situacao'].choices = [
            (valor, rotulo)
            for valor, rotulo in Solicitacao.Situacao.choices
            if valor in permitidas
        ]


class CadastroUsuarioForm(UserCreationForm):
    class Perfil(models.TextChoices):
        SOLICITANTE = 'SOLICITANTE', 'Solicitante'
        EQUIPE = 'EQUIPE', 'Equipe de apoio'

    nome_completo = forms.CharField(label='Nome completo', max_length=150)
    email = forms.EmailField(label='E-mail')
    perfil = forms.ChoiceField(
        label='Perfil de acesso',
        choices=Perfil.choices,
        initial=Perfil.SOLICITANTE,
        required=False,
        help_text=(
            'A equipe de apoio pode visualizar todas as solicitações, cadastrar '
            'recursos e atualizar situações.'
        ),
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = (
            'nome_completo',
            'email',
            'perfil',
            'username',
            'password1',
            'password2',
        )

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Este e-mail já está cadastrado.')
        return email

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.email = self.cleaned_data['email']
        partes_nome = self.cleaned_data['nome_completo'].strip().split(maxsplit=1)
        usuario.first_name = partes_nome[0]
        usuario.last_name = partes_nome[1] if len(partes_nome) > 1 else ''
        usuario.is_staff = self.cleaned_data.get('perfil') == self.Perfil.EQUIPE
        if commit:
            usuario.save()
        return usuario
