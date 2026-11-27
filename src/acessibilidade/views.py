from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import (
    FiltroSolicitacaoForm,
    RecursoForm,
    SolicitacaoForm,
    SituacaoSolicitacaoForm,
)
from .models import Recurso, Solicitacao
from .services import alterar_situacao


def inicio(request):
    return render(
        request,
        'acessibilidade/inicio.html',
        {
            'total_recursos': Recurso.objects.filter(ativo=True).count(),
            'total_solicitacoes': Solicitacao.objects.count(),
            'total_abertas': Solicitacao.objects.filter(
                situacao=Solicitacao.Situacao.ABERTA
            ).count(),
        },
    )


def listar_recursos(request):
    recursos = Recurso.objects.all()
    return render(
        request,
        'acessibilidade/listar_recursos.html',
        {'recursos': recursos},
    )


def cadastrar_recurso(request):
    form = RecursoForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        recurso = form.save()
        messages.success(request, f'Recurso "{recurso.nome}" cadastrado com sucesso.')
        return redirect('acessibilidade:listar_recursos')

    return render(
        request,
        'acessibilidade/form_recurso.html',
        {'form': form},
    )


def listar_solicitacoes(request):
    filtro_form = FiltroSolicitacaoForm(request.GET or None)
    solicitacoes = Solicitacao.objects.select_related('recurso')

    if filtro_form.is_valid():
        solicitante = filtro_form.cleaned_data.get('solicitante')
        recurso = filtro_form.cleaned_data.get('recurso')
        situacao = filtro_form.cleaned_data.get('situacao')
        if solicitante:
            solicitacoes = solicitacoes.filter(
                Q(solicitante__icontains=solicitante)
                | Q(contato__icontains=solicitante)
            )
        if recurso:
            solicitacoes = solicitacoes.filter(recurso=recurso)
        if situacao:
            solicitacoes = solicitacoes.filter(situacao=situacao)
    elif request.GET:
        messages.error(request, 'Revise os critérios de consulta informados.')

    return render(
        request,
        'acessibilidade/listar_solicitacoes.html',
        {
            'solicitacoes': solicitacoes,
            'filtro_form': filtro_form,
            'situacao_concluida': Solicitacao.Situacao.CONCLUIDA,
        },
    )


def cadastrar_solicitacao(request):
    form = SolicitacaoForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        solicitacao = form.save()
        messages.success(
            request,
            f'Solicitação #{solicitacao.pk} cadastrada com situação "Aberta".',
        )
        return redirect('acessibilidade:listar_solicitacoes')

    return render(
        request,
        'acessibilidade/form_solicitacao.html',
        {'form': form},
    )


def atualizar_situacao(request, solicitacao_id):
    solicitacao = get_object_or_404(Solicitacao, pk=solicitacao_id)
    form = SituacaoSolicitacaoForm(
        solicitacao,
        request.POST or None,
    )

    if request.method == 'POST' and form.is_valid():
        try:
            alterar_situacao(
                solicitacao,
                form.cleaned_data['situacao'],
            )
        except ValueError as erro:
            form.add_error('situacao', str(erro))
        else:
            messages.success(
                request,
                f'Situação da solicitação #{solicitacao.pk} atualizada.',
            )
            return redirect('acessibilidade:listar_solicitacoes')

    return render(
        request,
        'acessibilidade/form_situacao.html',
        {'form': form, 'solicitacao': solicitacao},
    )
