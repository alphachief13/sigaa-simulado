## 1. Introdução

**Necessidade.** Provas e tarefas de várias disciplinas competem pelo mesmo tempo. O estudante
precisa reunir os prazos e decidir, todo dia, o que estudar primeiro.

**Função principal.** O SIGAA Simulado responde à pergunta "O que estudar hoje?". O estudante
informa quanto tempo tem, e o algoritmo da Mochila 0/1, implementado na II Unidade, escolhe as
sessões mais importantes que cabem nesse tempo. O plano parte das provas e tarefas que cada
estudante mantém no banco de dados.

**Objetivo atendido.** Para o estudante, o sistema reduz prazos esquecidos e melhora o uso do
tempo. Para uma instituição de ensino, apoia a organização dos alunos sem expor dados
acadêmicos: os dados sincronizados são fictícios e não há conexão com o SIGAA real.

**Escopo da III Unidade.** A especificação da II Unidade foi reduzida a dois casos de uso, um
independente e um dependente. Os demais ficaram fora desta versão.

## 2. Artefatos

### 2.1 Painel MVP

| É | Não é |
| --- | --- |
| Um planejador de estudo para o dia | Um sistema de gestão acadêmica |
| Um organizador de provas e tarefas | Um cliente do SIGAA real |

| Faz | Não faz |
| --- | --- |
| Cadastra, edita, conclui e exclui compromissos | Não lança notas nem faltas |
| Simula a sincronização com o SIGAA, com três cursos fictícios | Não usa dados reais de alunos |
| Gera um plano que respeita o tempo livre | Não planeja vários dias de uma vez |

### 2.2 Estórias do usuário

| ID | Estória | Critério de aceitação |
| --- | --- | --- |
| EU1 | Como estudante, quero cadastrar e editar provas e tarefas para reunir meus prazos. | A lista aparece em ordem de prazo; prazo novo no passado é recusado. |
| EU2 | Como estudante, quero concluir um compromisso para que ele saia dos próximos planos. | O item fica riscado e não entra em um novo plano. |
| EU3 | Como estudante, quero escolher um curso e sincronizar com o SIGAA Simulado para não digitar tudo. | Sincronizar duas vezes não cria itens repetidos. |
| EU4 | Como estudante, quero informar meu tempo livre e receber um plano para saber o que estudar. | A soma das sessões não passa do tempo informado. |
| EU5 | Como estudante, quero rever o plano de hoje e o motivo de cada sessão para segui-lo com confiança. | O plano continua salvo ao sair e entrar de novo. |

### 2.3 Protótipos de baixa resolução

**P1. Compromissos (EU1, EU2 e EU3)**

```
+------------------------------------------------------------+
| SIGAA Simulado            Plano de hoje  Compromissos Sair |
+------------------------------------------------------------+
| Compromissos         [Sincronizar com o SIGAA] [Adicionar] |
|------------------------------------------------------------|
| Entrega do projeto        08/12    Concluir Editar Excluir |
| Programação Avançada      em 2 dias                        |
|------------------------------------------------------------|
| [Ver o que estudar hoje]                                   |
+------------------------------------------------------------+
```

**P2. Plano de hoje (EU4 e EU5)**

```
+------------------------------------------------------------+
| SIGAA Simulado            Plano de hoje  Compromissos Sair |
+------------------------------------------------------------+
| 1. Suas provas e tarefas: 5 compromissos prontos           |
| 2. Quanto tempo você tem? [30 min] [1 hora] [1h30] [2 h]   |
| 3. Estude nesta ordem                     85 de 90 minutos |
|------------------------------------------------------------|
| 1º Entrega do projeto                               35 min |
|    Vence em 2 dias. Importância 9 de 10.                   |
+------------------------------------------------------------+
```

## 3. UML: diagrama de casos de uso

![Diagrama de casos de uso](casos_de_uso.svg)

- **UC01 Manter compromissos (independente):** funciona sozinho.
- **UC02 Gerar plano do dia (dependente):** precisa de ao menos um compromisso pendente do UC01.

## 4. Matriz de rastreabilidade

**Casos de uso e artefatos**

| Caso de uso | Requisitos | Estórias | Protótipo |
| --- | --- | --- | --- |
| UC01 Manter compromissos | RF01, RF02, RF03 | EU1, EU2, EU3 | P1 |
| UC02 Gerar plano do dia | RF04, RF05 | EU4, EU5 | P2 |

**Requisitos e implementação**

| RF | App | Model | View | Template | URL | Doc |
| --- | --- | --- | --- | --- | --- | --- |
| RF01 Manter compromisso | compromissos | Compromisso | CompromissoListView | compromisso_list.html | /compromissos/ | uc01_compromissos.md |
| | | | CompromissoCreateView | compromisso_form.html | /compromissos/novo/ | |
| | | | CompromissoUpdateView | compromisso_form.html | /compromissos/editar/&lt;int:pk&gt;/ | |
| | | | CompromissoDeleteView | compromisso_confirm_delete.html | /compromissos/excluir/&lt;int:pk&gt;/ | |
| RF02 Concluir compromisso | compromissos | Compromisso | ConcluirView | Botão "Concluir" | /compromissos/concluir/&lt;int:pk&gt;/ | uc01_compromissos.md |
| RF03 Sincronizar com o SIGAA Simulado | compromissos | Compromisso | SincronizarView | sincronizar.html | /compromissos/sincronizar/ | uc01_compromissos.md |
| RF04 Gerar plano do dia | plano | Plano, Sessao | PlanoView (POST) | plano.html | /plano/ | uc02_plano.md |
| RF05 Consultar plano salvo | plano | Plano, Sessao | PlanoView (GET) | plano.html | /plano/ | uc02_plano.md |

## 5. Implementação

**Arquitetura.** Monólito Django em camadas. O template mostra os dados, a view recebe a
requisição, o serviço aplica as regras e o model grava no SQLite. A Mochila 0/1 fica em um módulo
próprio, sem depender do Django.

| Requisito do projeto | Onde está |
| --- | --- |
| Estrutura de dados | matriz em `plano/mochila.py`, heap em `plano/servicos.py`, dicionário e conjunto em `compromissos/importador.py` |
| Classes | models, forms, views e exceções; herança em `DoUsuarioMixin` e `ErroDePlano` |
| Persistência | SQLite pelo ORM do Django, com transações e restrições de unicidade |
| Modularização | apps `compromissos`, `plano` e `contas` |
| Tratamento de exceções | `ImportacaoError`, `TempoInsuficienteError`, `SemCompromissosError` e `ValidationError` |
| Interface | páginas web responsivas |

**Estruturas de dados**

| Estrutura | Motivo da escolha | Papel |
| --- | --- | --- |
| Matriz | Acesso por índice em O(1) | Guarda os subproblemas da mochila e permite recuperar as sessões escolhidas |
| Heap | Inserção e remoção em O(log n) | Entrega primeiro as sessões de maior valor |
| Dicionário | Busca pela chave em O(1), em média | Liga o curso escolhido aos seus compromissos |
| Conjunto | Busca em O(1), em média | Impede compromissos repetidos |

**Exceções**

| Exceção | Como é ativada | Como é tratada |
| --- | --- | --- |
| `TempoInsuficienteError` | Menos de 15 minutos livres | A view mostra a mensagem; o plano anterior continua salvo |
| `SemCompromissosError` | Nenhum compromisso pendente no prazo | A view pede para adicionar ou sincronizar |
| `ImportacaoError` | Arquivo ausente ou inválido, ou curso inexistente | A view mostra a mensagem; nada é gravado |
| `ValidationError` | Dado inválido no formulário ou excesso de tentativas de login | O formulário mostra a mensagem |

**Validação.** São 32 testes automatizados. Um deles compara a Mochila 0/1 com a força bruta em
300 casos aleatórios.

**Segurança**

- As senhas são gravadas com hash, e senhas fracas são recusadas.
- Após 5 senhas erradas, o login daquele usuário espera 1 minuto.
- Toda página interna exige login, e cada pessoa só acessa os próprios dados.
- O Django protege contra CSRF, XSS e SQL injection.
- Em produção, o acesso usa HTTPS e a chave secreta fica fora do repositório.

**Telas do sistema**

Plano de hoje, a tela inicial, em três passos:

![Plano de hoje](img/tela_plano.png)

Compromissos, a lista que alimenta o plano:

![Compromissos](img/tela_compromissos.png)

## 6. Link para o código

<https://github.com/alphachief13/sigaa-simulado>

## 7. Link para o projeto final

<https://victorcordeiro.pythonanywhere.com>

Para testar: entre no sistema, clique em **Sincronizar com o SIGAA**, escolha um curso e clique em quanto tempo você tem.
