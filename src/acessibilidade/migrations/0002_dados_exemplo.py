from django.db import migrations


def criar_dados_exemplo(apps, schema_editor):
    Recurso = apps.get_model('acessibilidade', 'Recurso')
    recursos = [
        (
            'Leitor de tela',
            'TECNOLOGIA',
            'Software que converte textos e elementos da tela em áudio.',
        ),
        (
            'Material em formato acessível',
            'MATERIAL',
            'Apostilas ampliadas, digitais ou em Braille.',
        ),
        (
            'Orientação de apoio acadêmico',
            'APOIO',
            'Atendimento para organizar estudos e combinar ajustes necessários.',
        ),
    ]
    for nome, categoria, descricao in recursos:
        Recurso.objects.get_or_create(
            nome=nome,
            defaults={'categoria': categoria, 'descricao': descricao},
        )


def remover_dados_exemplo(apps, schema_editor):
    Recurso = apps.get_model('acessibilidade', 'Recurso')
    Recurso.objects.filter(
        nome__in=[
            'Leitor de tela',
            'Material em formato acessível',
            'Orientação de apoio acadêmico',
        ]
    ).delete()


class Migration(migrations.Migration):
    dependencies = [('acessibilidade', '0001_initial')]

    operations = [migrations.RunPython(criar_dados_exemplo, remover_dados_exemplo)]
