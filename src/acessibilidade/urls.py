from django.urls import path

from . import views

app_name = 'acessibilidade'

urlpatterns = [
    path('', views.inicio, name='inicio'),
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
