from django.db import transaction

from .models import Solicitacao


@transaction.atomic
def alterar_situacao(solicitacao, nova_situacao):
    situacao_atual = Solicitacao.objects.select_for_update().get(
        pk=solicitacao.pk
    ).situacao

    if nova_situacao not in Solicitacao.TRANSICOES_PERMITIDAS[situacao_atual]:
        raise ValueError(
            'A alteração solicitada não é permitida para a situação atual.'
        )

    solicitacao.situacao = nova_situacao
    solicitacao.save(update_fields=['situacao', 'atualizada_em'])
    return solicitacao
