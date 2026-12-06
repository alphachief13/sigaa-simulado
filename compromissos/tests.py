import tempfile
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .importador import ImportacaoError, carregar_cursos, importar_compromissos
from .models import Compromisso


class CompromissosTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user("ana")
        self.bia = User.objects.create_user("bia")
        self.client.force_login(self.ana)
        self.hoje = timezone.localdate()
        self.dados = {
            "disciplina": "Física",
            "titulo": "Prova 1",
            "tipo": "prova",
            "prazo": (self.hoje + timedelta(days=3)).isoformat(),
            "peso": 7,
        }

    def criar(self, usuario, **extra):
        return Compromisso.objects.create(
            usuario=usuario, **{**self.dados, "prazo": self.hoje + timedelta(days=3), **extra}
        )

    def test_cadastra_edita_lista_e_exclui(self):
        self.client.post(reverse("compromisso_create"), self.dados)
        item = Compromisso.objects.get()
        self.assertEqual(item.usuario, self.ana)
        url = reverse("compromisso_update", args=[item.pk])
        # a data precisa chegar ao navegador no formato do campo type="date"
        self.assertContains(self.client.get(url), f'value="{self.dados["prazo"]}"')
        self.client.post(url, {**self.dados, "titulo": "Prova final"})
        self.assertContains(self.client.get(reverse("compromisso_list")), "Prova final")
        url = reverse("compromisso_delete", args=[item.pk])
        self.assertContains(self.client.get(url), "Prova final")
        self.client.post(url)
        self.assertFalse(Compromisso.objects.exists())

    def test_resumo_da_lista(self):
        self.criar(self.ana, prazo=self.hoje - timedelta(days=1))
        proximo = self.criar(self.ana, prazo=self.hoje + timedelta(days=7))
        self.criar(self.ana, prazo=self.hoje + timedelta(days=8))
        self.criar(self.ana, concluido=True)
        contexto = self.client.get(reverse("compromisso_list")).context
        totais = [contexto[f"total_{nome}"] for nome in ("pendentes", "semana", "concluidos")]
        self.assertEqual(totais, [3, 1, 1])
        self.assertEqual(contexto["proximo"], proximo)

    def test_recusa_prazo_passado_e_peso_invalido(self):
        ontem = (self.hoje - timedelta(days=1)).isoformat()
        for erro in ({"prazo": ontem}, {"peso": 11}, {"peso": 0}, {"titulo": ""}):
            with self.subTest(erro):
                resposta = self.client.post(reverse("compromisso_create"), {**self.dados, **erro})
                self.assertTrue(resposta.context["form"].errors)
        self.assertFalse(Compromisso.objects.exists())

    def test_atrasado_pode_ser_editado_sem_mudar_o_prazo(self):
        ontem = self.hoje - timedelta(days=1)
        item = self.criar(self.ana, prazo=ontem)
        dados = {**self.dados, "prazo": ontem.isoformat(), "titulo": "Novo"}
        resposta = self.client.post(reverse("compromisso_update", args=[item.pk]), dados)
        self.assertEqual(resposta.status_code, 302)

    def test_conclui_e_reabre(self):
        item = self.criar(self.ana)
        url = reverse("compromisso_concluir", args=[item.pk])
        for esperado in (True, False):
            self.client.post(url)
            item.refresh_from_db()
            self.assertEqual(item.concluido, esperado)
        self.assertEqual(self.client.get(url).status_code, 405)

    def test_nao_acessa_compromisso_de_outra_pessoa(self):
        alheio = self.criar(self.bia, titulo="Segredo")
        self.assertNotContains(self.client.get(reverse("compromisso_list")), "Segredo")
        for rota in ("update", "delete", "concluir"):
            url = reverse(f"compromisso_{rota}", args=[alheio.pk])
            self.assertEqual(self.client.post(url, self.dados).status_code, 404)
        alheio.refresh_from_db()
        self.assertEqual((alheio.titulo, alheio.concluido), ("Segredo", False))

    def sincronizar(self, curso):
        url = reverse("compromisso_sincronizar")
        return self.client.post(url, {"curso": curso}, follow=True)

    def test_tela_mostra_os_cursos(self):
        resposta = self.client.get(reverse("compromisso_sincronizar"))
        for texto in ("Ciências e Tecnologia", "Engenharia de Computação", "Banco de Dados"):
            self.assertContains(resposta, texto)

    def test_todos_os_cursos_tem_dados_validos_e_codigos_unicos(self):
        for curso, dados in carregar_cursos().items():
            total = importar_compromissos(self.ana, curso)
            self.assertEqual(total, len(dados["compromissos"]))
        for item in Compromisso.objects.all():
            item.full_clean()

    def test_sincronizar_duas_vezes_nao_duplica(self):
        for mensagem in ("5 compromissos sincronizados", "Tudo já estava em dia"):
            self.assertContains(self.sincronizar("ciencias-e-tecnologia"), mensagem)
            self.assertEqual(Compromisso.objects.filter(usuario=self.ana).count(), 5)

    def test_curso_desconhecido_vira_mensagem(self):
        self.assertContains(self.sincronizar("outro"), "Escolha um dos cursos")
        self.assertFalse(Compromisso.objects.exists())

    def test_arquivo_ausente_ou_invalido_gera_importacao_error(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "dados.json"
            for conteudo in (None, "{", "[]", '{"x": {}}', '{"x": {"compromissos": [1]}}'):
                if conteudo is not None:
                    arquivo.write_text(conteudo)
                with self.subTest(conteudo), self.assertRaises(ImportacaoError):
                    importar_compromissos(self.ana, "x", arquivo)
        self.assertFalse(Compromisso.objects.exists())

    def test_erro_ao_ler_os_cursos_vira_mensagem(self):
        erro = ImportacaoError("Falha ao ler.")
        with patch("compromissos.views.carregar_cursos", side_effect=erro):
            resposta = self.client.get(reverse("compromisso_sincronizar"), follow=True)
        self.assertContains(resposta, "Falha ao ler.")

    def test_html_digitado_e_escapado(self):
        self.criar(self.ana, titulo="<script>alert(1)</script>")
        resposta = self.client.get(reverse("compromisso_list"))
        self.assertNotContains(resposta, "<script>alert(1)")

    def test_post_sem_token_csrf_e_recusado(self):
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(self.ana)
        self.assertEqual(cliente.post(reverse("compromisso_sincronizar")).status_code, 403)
