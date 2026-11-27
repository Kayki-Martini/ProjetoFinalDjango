from datetime import date

from django.test import TestCase
from django.urls import reverse

from .models import Recurso, Solicitacao
from .services import alterar_situacao


class RecursoTestes(TestCase):
    def test_nao_aceita_nome_vazio(self):
        total_inicial = Recurso.objects.count()
        resposta = self.client.post(
            reverse('acessibilidade:cadastrar_recurso'),
            {
                'nome': '   ',
                'categoria': Recurso.Categoria.APOIO,
                'descricao': 'Teste',
                'ativo': 'on',
            },
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'Este campo é obrigatório.')
        self.assertEqual(Recurso.objects.count(), total_inicial)


class SolicitacaoTestes(TestCase):
    def setUp(self):
        self.recurso = Recurso.objects.create(
            nome='Leitor de tela de teste',
            categoria=Recurso.Categoria.TECNOLOGIA,
            descricao='Software para leitura da tela.',
        )

    def dados_solicitacao(self, **alteracoes):
        dados = {
            'solicitante': 'Mariana Silva',
            'contato': 'mariana@campus.edu',
            'recurso': self.recurso.pk,
            'data_desejada': date(2026, 12, 10),
            'descricao': 'Apoio para acessar as atividades.',
        }
        dados.update(alteracoes)
        return dados

    def criar_solicitacao(self, **alteracoes):
        dados = self.dados_solicitacao(**alteracoes)
        dados['recurso'] = self.recurso
        return Solicitacao.objects.create(**dados)

    def test_cadastra_solicitacao_com_situacao_aberta(self):
        resposta = self.client.post(
            reverse('acessibilidade:cadastrar_solicitacao'),
            self.dados_solicitacao(),
            follow=True,
        )

        solicitacao = Solicitacao.objects.get()
        self.assertEqual(solicitacao.situacao, Solicitacao.Situacao.ABERTA)
        self.assertContains(resposta, 'cadastrada com situação')

    def test_rejeita_recurso_inexistente(self):
        resposta = self.client.post(
            reverse('acessibilidade:cadastrar_solicitacao'),
            self.dados_solicitacao(recurso=9999),
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'Faça uma escolha válida')
        self.assertEqual(Solicitacao.objects.count(), 0)

    def test_rejeita_campos_com_apenas_espacos(self):
        resposta = self.client.post(
            reverse('acessibilidade:cadastrar_solicitacao'),
            self.dados_solicitacao(solicitante='   '),
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'Este campo é obrigatório')
        self.assertEqual(Solicitacao.objects.count(), 0)

    def test_consulta_por_solicitante_recurso_e_situacao(self):
        solicitacao = self.criar_solicitacao()
        Recurso.objects.create(
            nome='Material em Braille',
            categoria=Recurso.Categoria.MATERIAL,
        )
        self.criar_solicitacao(
            solicitante='João Souza',
            contato='joao@campus.edu',
        )

        resposta = self.client.get(
            reverse('acessibilidade:listar_solicitacoes'),
            {
                'solicitante': 'Mariana',
                'recurso': self.recurso.pk,
                'situacao': Solicitacao.Situacao.ABERTA,
            },
        )

        self.assertContains(resposta, f'#{solicitacao.pk}')
        self.assertNotContains(resposta, 'João Souza')

    def test_altera_para_em_atendimento_e_depois_para_concluida(self):
        solicitacao = self.criar_solicitacao()

        alterar_situacao(solicitacao, Solicitacao.Situacao.EM_ATENDIMENTO)
        alterar_situacao(solicitacao, Solicitacao.Situacao.CONCLUIDA)
        solicitacao.refresh_from_db()

        self.assertEqual(
            solicitacao.situacao,
            Solicitacao.Situacao.CONCLUIDA,
        )

    def test_impede_pular_da_abertura_para_a_conclusao(self):
        solicitacao = self.criar_solicitacao()

        with self.assertRaisesMessage(ValueError, 'não é permitida'):
            alterar_situacao(solicitacao, Solicitacao.Situacao.CONCLUIDA)

        solicitacao.refresh_from_db()
        self.assertEqual(solicitacao.situacao, Solicitacao.Situacao.ABERTA)
