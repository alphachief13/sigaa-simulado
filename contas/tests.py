from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse


class ContasTests(TestCase):
    def setUp(self):
        cache.clear()
        self.usuario = User.objects.create_user("ana", password="senha-Forte-123")

    def entrar(self, senha):
        return self.client.post(reverse("entrar"), {"username": "ana", "password": senha})

    def test_cadastro_cria_conta_com_hash_e_entra(self):
        dados = {"username": "bia", "password1": "senha-Forte-123", "password2": "senha-Forte-123"}
        resposta = self.client.post(reverse("cadastro"), dados)
        self.assertRedirects(resposta, reverse("compromisso_list"))
        self.assertNotIn("senha-Forte-123", User.objects.get(username="bia").password)

    def test_cadastro_recusa_senha_fraca(self):
        dados = {"username": "bia", "password1": "12345678", "password2": "12345678"}
        self.assertEqual(self.client.post(reverse("cadastro"), dados).status_code, 200)
        self.assertFalse(User.objects.filter(username="bia").exists())

    def test_login_correto(self):
        self.assertRedirects(self.entrar("senha-Forte-123"), reverse("compromisso_list"))

    def test_bloqueia_depois_de_cinco_senhas_erradas(self):
        for _ in range(5):
            self.assertContains(self.entrar("errada"), "corretos")
        self.assertContains(self.entrar("senha-Forte-123"), "Muitas tentativas")
        cache.clear()  # equivale a esperar o bloqueio expirar
        self.assertEqual(self.entrar("senha-Forte-123").status_code, 302)

    def test_paginas_exigem_login(self):
        for rota in ("compromisso_list", "compromisso_create", "plano"):
            url = reverse(rota)
            self.assertRedirects(self.client.get(url), f"{reverse('entrar')}?next={url}")
