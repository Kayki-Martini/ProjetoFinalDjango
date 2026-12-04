from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = 'acessibilidade'

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path(
        'entrar/',
        auth_views.LoginView.as_view(
            template_name='acessibilidade/entrar.html',
            redirect_authenticated_user=True,
        ),
        name='entrar',
    ),
    path(
        'sair/',
        auth_views.LogoutView.as_view(),
        name='sair',
    ),
    path('cadastro/', views.cadastrar_usuario, name='cadastrar_usuario'),
    path('recursos/', views.listar_recursos, name='listar_recursos'),
    path('recursos/novo/', views.cadastrar_recurso, name='cadastrar_recurso'),
    path(
        'solicitacoes/',
        views.listar_solicitacoes,
        name='listar_solicitacoes',
    ),
    path(
        'solicitacoes/nova/',
        views.cadastrar_solicitacao,
        name='cadastrar_solicitacao',
    ),
    path(
        'solicitacoes/<int:solicitacao_id>/situacao/',
        views.atualizar_situacao,
        name='atualizar_situacao',
    ),
]
