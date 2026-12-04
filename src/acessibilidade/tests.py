from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Recurso, Solicitacao
from .services import alterar_situacao


class RecursoTestes(TestCase):
    def setUp(self):
        self.equipe = User.objects.create_user(
            username='equipe',
            password='senha-segura-123',
            is_staff=True,
        )
        self.client.force_login(self.equipe)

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
        self.usuario = User.objects.create_user(
            username='mariana',
            password='senha-segura-123',
            first_name='Mariana',
            last_name='Silva',
            email='mariana@campus.edu',
        )
        self.client.force_login(self.usuario)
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
        dados['usuario'] = self.usuario
        return Solicitacao.objects.create(**dados)

    def test_cadastra_solicitacao_com_situacao_aberta(self):
        resposta = self.client.post(
            reverse('acessibilidade:cadastrar_solicitacao'),
            self.dados_solicitacao(),
            follow=True,
        )

        solicitacao = Solicitacao.objects.get()
        self.assertEqual(solicitacao.situacao, Solicitacao.Situacao.ABERTA)
        self.assertEqual(solicitacao.usuario, self.usuario)
        self.assertEqual(solicitacao.solicitante, 'Mariana Silva')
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
            self.dados_solicitacao(descricao='   '),
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'Este campo é obrigatório')
        self.assertEqual(Solicitacao.objects.count(), 0)

    def test_consulta_por_solicitante_recurso_e_situacao(self):
        equipe = User.objects.create_user(
            username='equipe-consulta',
            password='senha-segura-123',
            is_staff=True,
        )
        self.client.force_login(equipe)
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


class AutenticacaoTestes(TestCase):
    def setUp(self):
        self.solicitante = User.objects.create_user(
            username='aluna',
            password='senha-segura-123',
            email='aluna@campus.edu',
        )
        self.outro_usuario = User.objects.create_user(
            username='outro',
            password='senha-segura-123',
        )
        self.equipe = User.objects.create_user(
            username='apoio',
            password='senha-segura-123',
            is_staff=True,
        )
        self.recurso = Recurso.objects.create(
            nome='Apoio de teste',
            categoria=Recurso.Categoria.APOIO,
        )
        self.propria = Solicitacao.objects.create(
            usuario=self.solicitante,
            solicitante='Aluna',
            contato='aluna@campus.edu',
            recurso=self.recurso,
            data_desejada=date(2026, 12, 12),
            descricao='Minha solicitação.',
        )
        self.outra = Solicitacao.objects.create(
            usuario=self.outro_usuario,
            solicitante='Outro',
            contato='outro@campus.edu',
            recurso=self.recurso,
            data_desejada=date(2026, 12, 13),
            descricao='Solicitação privada.',
        )

    def test_usuario_anonimo_e_redirecionado_para_login(self):
        resposta = self.client.get(
            reverse('acessibilidade:listar_solicitacoes')
        )

        self.assertRedirects(
            resposta,
            f"{reverse('acessibilidade:entrar')}?next="
            f"{reverse('acessibilidade:listar_solicitacoes')}",
        )

    def test_solicitante_visualiza_apenas_as_proprias_solicitacoes(self):
        self.client.force_login(self.solicitante)

        resposta = self.client.get(
            reverse('acessibilidade:listar_solicitacoes')
        )

        self.assertContains(resposta, 'Minha solicitação.')
        self.assertNotContains(resposta, 'Solicitação privada.')

    def test_solicitante_nao_altera_situacao_nem_cadastra_recurso(self):
        self.client.force_login(self.solicitante)

        recurso = self.client.post(
            reverse('acessibilidade:cadastrar_recurso'),
            {
                'nome': 'Recurso não autorizado',
                'categoria': Recurso.Categoria.APOIO,
            },
        )
        situacao = self.client.post(
            reverse(
                'acessibilidade:atualizar_situacao',
                args=[self.propria.pk],
            ),
            {'situacao': Solicitacao.Situacao.EM_ATENDIMENTO},
        )

        self.assertEqual(recurso.status_code, 403)
        self.assertEqual(situacao.status_code, 403)

    def test_equipe_visualiza_todas_as_solicitacoes(self):
        self.client.force_login(self.equipe)

        resposta = self.client.get(
            reverse('acessibilidade:listar_solicitacoes')
        )

        self.assertContains(resposta, 'Minha solicitação.')
        self.assertContains(resposta, 'Solicitação privada.')

    def test_cadastro_cria_usuario_solicitante(self):
        resposta = self.client.post(
            reverse('acessibilidade:cadastrar_usuario'),
            {
                'nome_completo': 'Carlos Almeida',
                'email': 'carlos@campus.edu',
                'perfil': 'SOLICITANTE',
                'username': 'carlos',
                'password1': 'Senha-forte-2026',
                'password2': 'Senha-forte-2026',
            },
            follow=True,
        )

        usuario = User.objects.get(username='carlos')
        self.assertFalse(usuario.is_staff)
        self.assertEqual(usuario.get_full_name(), 'Carlos Almeida')
        self.assertContains(resposta, 'Conta criada com sucesso')

    def test_cadastro_da_equipe_concede_acesso_gerencial(self):
        resposta = self.client.post(
            reverse('acessibilidade:cadastrar_usuario'),
            {
                'nome_completo': 'Equipe Campus',
                'email': 'equipe@campus.edu',
                'username': 'equipe-campus',
                'perfil': 'EQUIPE',
                'password1': 'Senha-forte-2026',
                'password2': 'Senha-forte-2026',
            },
            follow=True,
        )

        usuario = User.objects.get(username='equipe-campus')
        self.assertTrue(usuario.is_staff)
        self.assertContains(resposta, 'Conta criada com sucesso')
        self.assertTrue(usuario.is_staff)
