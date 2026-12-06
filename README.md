# SIGAA Simulado

Sistema web que organiza provas e tarefas e monta o plano de estudo do dia com o algoritmo da
**Mochila 0/1**. Projeto da III Unidade de Programação Avançada (UFRN, 2026.2).
Aluno: Victor Manuel Valentim Cordeiro.

**Acesse:** <https://victorcordeiro.pythonanywhere.com>

A sincronização é uma simulação, com dados fictícios: o sistema não acessa o SIGAA real.

![Lista de compromissos](docs/img/tela_compromissos.png)

## Como rodar

Requer Python 3.12 ou mais novo.

```bash
git clone https://github.com/alphachief13/sigaa-simulado
cd sigaa-simulado
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Abra <http://127.0.0.1:8000>.

## Como usar

1. Crie uma conta.
2. Clique em **Sincronizar com o SIGAA** e escolha um curso, ou clique em **Adicionar**.
3. Abra **Plano de hoje**, informe seus minutos livres e clique em **Gerar plano**.

## Organização

| Pasta | Responsabilidade |
| --- | --- |
| `compromissos/` | UC01, independente: manter, concluir e sincronizar compromissos |
| `plano/` | UC02, depende do UC01: gerar e consultar o plano do dia |
| `contas/` | cadastro e login com limite de tentativas |
| `config/` | configurações e rotas principais |

O algoritmo está em [`plano/mochila.py`](plano/mochila.py).

## Testes

```bash
python manage.py test
```

## Documentos

- [Documento de requisitos (PDF)](docs/entrega/documento_de_requisitos.pdf)
- [UC01: Manter compromissos](docs/uc01_compromissos.md)
- [UC02: Gerar plano do dia](docs/uc02_plano.md)
- [Implantação no PythonAnywhere](docs/implantacao.md)

A entrega da II Unidade está na tag
[`unidade-2`](https://github.com/alphachief13/sigaa-simulado/tree/unidade-2).
