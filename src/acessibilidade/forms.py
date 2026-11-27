from django import forms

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

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['recurso'].queryset = Recurso.objects.filter(ativo=True)
        self.fields['recurso'].empty_label = 'Selecione um recurso ou serviço'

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
