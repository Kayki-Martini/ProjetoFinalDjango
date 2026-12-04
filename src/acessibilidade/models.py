from django.conf import settings
from django.db import models


class Recurso(models.Model):
    class Categoria(models.TextChoices):
        TECNOLOGIA = 'TECNOLOGIA', 'Tecnologia assistiva'
        INTERPRETACAO = 'INTERPRETACAO', 'Interpretação ou comunicação'
        MATERIAL = 'MATERIAL', 'Material acessível'
        APOIO = 'APOIO', 'Apoio acadêmico'
        OUTRO = 'OUTRO', 'Outro'

    nome = models.CharField('nome', max_length=100, unique=True)
    categoria = models.CharField(
        'categoria',
        max_length=20,
        choices=Categoria.choices,
    )
    descricao = models.TextField('descrição', blank=True)
    ativo = models.BooleanField('disponível', default=True)

    class Meta:
        ordering = ['nome']
        verbose_name = 'recurso'
        verbose_name_plural = 'recursos'

    def __str__(self):
        return self.nome


class Solicitacao(models.Model):
    class Situacao(models.TextChoices):
        ABERTA = 'ABERTA', 'Aberta'
        EM_ATENDIMENTO = 'EM_ATENDIMENTO', 'Em atendimento'
        CONCLUIDA = 'CONCLUIDA', 'Concluída'

    TRANSICOES_PERMITIDAS = {
        Situacao.ABERTA: (Situacao.EM_ATENDIMENTO,),
        Situacao.EM_ATENDIMENTO: (Situacao.CONCLUIDA,),
        Situacao.CONCLUIDA: (),
    }

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='solicitacoes',
        verbose_name='usuário',
        null=True,
        blank=True,
    )
    solicitante = models.CharField('solicitante', max_length=120)
    contato = models.CharField('contato', max_length=120)
    recurso = models.ForeignKey(
        Recurso,
        on_delete=models.PROTECT,
        related_name='solicitacoes',
        verbose_name='recurso ou serviço',
    )
    data_desejada = models.DateField('data desejada')
    descricao = models.TextField('descrição da necessidade')
    situacao = models.CharField(
        'situação',
        max_length=20,
        choices=Situacao.choices,
        default=Situacao.ABERTA,
    )
    criada_em = models.DateTimeField('criada em', auto_now_add=True)
    atualizada_em = models.DateTimeField('atualizada em', auto_now=True)

    class Meta:
        ordering = ['-criada_em']
        verbose_name = 'solicitação'
        verbose_name_plural = 'solicitações'

    def __str__(self):
        return f'{self.solicitante} - {self.recurso}'

    def proximas_situacoes(self):
        return self.TRANSICOES_PERMITIDAS[self.situacao]
