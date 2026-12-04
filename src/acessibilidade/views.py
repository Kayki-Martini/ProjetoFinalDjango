from functools import wraps

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import (
    CadastroUsuarioForm,
    FiltroSolicitacaoForm,
    RecursoForm,
    SolicitacaoForm,
    SituacaoSolicitacaoForm,
)
from .models import Recurso, Solicitacao
from .services import alterar_situacao


def eh_equipe(usuario):
    return usuario.is_authenticated and usuario.is_staff


def somente_equipe(view_func):
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if not request.user.is_staff:
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return wrapped


def inicio(request):
    solicitacoes = Solicitacao.objects.all()
    if request.user.is_authenticated and not request.user.is_staff:
        solicitacoes = solicitacoes.filter(usuario=request.user)

    return render(
        request,
        'acessibilidade/inicio.html',
        {
            'total_recursos': Recurso.objects.filter(ativo=True).count(),
            'total_solicitacoes': solicitacoes.count()
            if request.user.is_authenticated
            else 0,
            'total_abertas': solicitacoes.filter(
                situacao=Solicitacao.Situacao.ABERTA
            ).count()
            if request.user.is_authenticated
            else 0,
        },
    )


def cadastrar_usuario(request):
    if request.user.is_authenticated:
        return redirect('acessibilidade:inicio')

    form = CadastroUsuarioForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        usuario = form.save()
        login(request, usuario)
        messages.success(
            request,
            'Conta criada com sucesso. Você já pode fazer uma solicitação.',
        )
        return redirect('acessibilidade:inicio')

    return render(
        request,
        'acessibilidade/cadastro.html',
        {'form': form},
    )


@login_required
def listar_recursos(request):
    recursos = Recurso.objects.all()
    return render(
        request,
        'acessibilidade/listar_recursos.html',
        {'recursos': recursos},
    )


@somente_equipe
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


@login_required
def listar_solicitacoes(request):
    filtro_form = FiltroSolicitacaoForm(
        request.GET or None,
        pode_filtrar_solicitante=request.user.is_staff,
    )
    solicitacoes = Solicitacao.objects.select_related('recurso')
    if not request.user.is_staff:
        solicitacoes = solicitacoes.filter(usuario=request.user)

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


@login_required
def cadastrar_solicitacao(request):
    form = SolicitacaoForm(
        request.POST or None,
        usuario=request.user,
    )
    if request.method == 'POST' and form.is_valid():
        solicitacao = form.save(commit=False)
        solicitacao.usuario = request.user
        if not request.user.is_staff:
            solicitacao.solicitante = (
                request.user.get_full_name() or request.user.username
            )
            solicitacao.contato = request.user.email
        solicitacao.save()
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


@somente_equipe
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
