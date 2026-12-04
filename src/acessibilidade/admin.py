from django.contrib import admin

from .models import Recurso, Solicitacao


@admin.register(Recurso)
class RecursoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'categoria', 'ativo')
    list_filter = ('categoria', 'ativo')
    search_fields = ('nome', 'descricao')


@admin.register(Solicitacao)
class SolicitacaoAdmin(admin.ModelAdmin):
    list_display = ('id', 'solicitante', 'recurso', 'situacao', 'usuario')
    list_filter = ('situacao', 'recurso')
    search_fields = ('solicitante', 'contato', 'usuario__username')
