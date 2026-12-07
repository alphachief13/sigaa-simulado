import random
from datetime import timedelta
from itertools import combinations
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import timezone

from compromissos.importador import importar_compromissos
from compromissos.models import Compromisso

from .excecoes import SemCompromissosError, TempoInsuficienteError
from .mochila import Item, mochila_01
from .models import Plano, Sessao
from .servicos import gerar_plano, ordenar_por_valor


def forca_bruta(itens, capacidade):
    """Testa todas as combinações; serve para conferir a programação dinâmica."""
    return max(
        sum(item.valor for item in grupo)
        for tamanho in range(len(itens) + 1)
        for grupo in combinations(itens, tamanho)
        if sum(item.peso for item in grupo) <= capacidade
    )


class MochilaTests(SimpleTestCase):
    def test_exemplo_classico(self):
        itens = [Item(10, 60), Item(20, 100), Item(30, 120)]
        self.assertEqual(mochila_01(itens, 50), itens[1:])

    def test_bordas(self):
        self.assertEqual(mochila_01([], 10), [])
        self.assertEqual(mochila_01([Item(5, 9)], 0), [])
        self.assertEqual(mochila_01([Item(5, 9)], 4), [])

    def test_igual_a_forca_bruta_em_300_casos_aleatorios(self):
        for semente in range(300):
            rnd = random.Random(semente)
            itens = [Item(rnd.randint(0, 15), rnd.randint(0, 40)) for _ in range(rnd.randint(0, 9))]
            capacidade = rnd.randint(0, 40)
            escolhidos = mochila_01(itens, capacidade)
            self.assertLessEqual(sum(i.peso for i in escolhidos), capacidade)
            self.assertEqual(sum(i.valor for i in escolhidos), forca_bruta(itens, capacidade))

    def test_recusa_numeros_negativos(self):
        for itens, capacidade in (([], -1), ([Item(-1, 1)], 5), ([Item(1, -1)], 5)):
            with self.assertRaises(ValueError):
                mochila_01(itens, capacidade)

    def test_heap_ordena_do_maior_para_o_menor_valor(self):
        itens = [Item(1, 5), Item(1, 9), Item(1, 5), Item(1, 7)]
        self.assertEqual([i.valor for i in ordenar_por_valor(itens)], [9, 7, 5, 5])


class PlanoTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user("ana")
        self.client.force_login(self.ana)

    def test_plano_respeita_o_tempo_livre(self):
        importar_compromissos(self.ana, "ciencias-e-tecnologia")
        for minutos in (15, 34, 90, 480):
            with self.subTest(minutos):
                plano = gerar_plano(self.ana, minutos)
                self.assertTrue(0 < plano.minutos_usados <= minutos)

    def test_gerar_de_novo_substitui_o_plano_do_dia(self):
        importar_compromissos(self.ana, "ciencias-e-tecnologia")
        gerar_plano(self.ana, 480)
        gerar_plano(self.ana, 15)
        self.assertEqual((Plano.objects.count(), Sessao.objects.count()), (1, 1))

    def test_ignora_concluido_atrasado_e_de_outra_pessoa(self):
        hoje = timezone.localdate()
        base = {"disciplina": "X", "titulo": "Y", "tipo": "prova", "prazo": hoje}
        Compromisso.objects.create(usuario=self.ana, concluido=True, **base)
        atrasado = {**base, "prazo": hoje - timedelta(days=1)}
        Compromisso.objects.create(usuario=self.ana, **atrasado)
        Compromisso.objects.create(usuario=User.objects.create_user("bia"), **base)
        with self.assertRaises(SemCompromissosError):
            gerar_plano(self.ana, 60)

    def test_tempo_insuficiente_mantem_o_plano_anterior(self):
        importar_compromissos(self.ana, "ciencias-e-tecnologia")
        gerar_plano(self.ana, 90)
        with self.assertRaises(TempoInsuficienteError):
            gerar_plano(self.ana, 5)
        self.assertEqual(Plano.objects.get().minutos_livres, 90)

    def test_falha_do_banco_desfaz_a_gravacao(self):
        importar_compromissos(self.ana, "ciencias-e-tecnologia")
        usados = gerar_plano(self.ana, 90).minutos_usados
        with patch("plano.servicos.Sessao.objects.bulk_create", side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                gerar_plano(self.ana, 15)
        plano = Plano.objects.get()
        self.assertEqual((plano.minutos_livres, plano.minutos_usados), (90, usados))

    def test_tela_gera_mostra_e_explica_os_erros(self):
        url = reverse("plano")
        resposta = self.client.post(url, {"minutos": 90}, follow=True)
        self.assertContains(resposta, "Adicione ou sincronize")
        importar_compromissos(self.ana, "ciencias-e-tecnologia")
        resposta = self.client.post(url, {"minutos": 5}, follow=True)
        self.assertContains(resposta, "pelo menos 15 minutos")
        self.client.post(url, {"minutos": 90})
        self.assertContains(self.client.get(url), "Entrega do projeto")
        for invalido in ("abc", 0, 481):
            resposta = self.client.post(url, {"minutos": invalido})
            self.assertTrue(resposta.context["form"].errors)

    def test_tela_inicial_orienta_quem_ainda_nao_tem_compromissos(self):
        self.assertRedirects(self.client.get("/"), reverse("plano"))
        self.assertContains(self.client.get(reverse("plano")), "Comece por aqui")
        importar_compromissos(self.ana, "ciencias-e-tecnologia")
        resposta = self.client.get(reverse("plano"))
        self.assertNotContains(resposta, "Comece por aqui")
        self.assertEqual(resposta.context["disponiveis"], 5)

    def test_plano_de_outra_pessoa_nao_aparece(self):
        bia = User.objects.create_user("bia")
        importar_compromissos(bia, "ciencias-e-tecnologia")
        gerar_plano(bia, 90)
        self.assertIsNone(self.client.get(reverse("plano")).context["plano"])
