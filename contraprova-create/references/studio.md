# Studio: criar, configurar, verificar e operar sem errar de canal

**Ambiente:** o navegador logado na conta Google do dono. Use a ferramenta de navegador que houver na sessão (Claude in
Chrome, navegador do app do Claude, navegador do Codex, uso do computador); sem nenhuma, guie o dono tela a tela e peça
a confirmação de cada passo. Os nomes de menu abaixo estão como aparecem no Studio em português, com o inglês entre
parênteses quando ajuda.

## 0. Antes de tocar no Studio
- [ ] Pedido escrito do dono que cubra **criar o canal** (SKILL.md, "Pare e pergunte").
- [ ] Nome e handle aprovados, ou delegados por escrito. O kit (`marca/assets/`) e o `marca/textos.md` estão prontos e
  conferidos (`conferir_ativos.py`, `conferir_textos.py`).
- [ ] **Canal ativo do youtube.com.** Ele vale para o navegador inteiro, e outras pessoas ou sessões podem estar usando o
  canal principal do dono.
  - A troca precisa de OK. Já contam como OK o pedido de criar o canal (a criação troca sozinha) e o pedido de uma
    tarefa que só se faz com a troca (verificar, postar). **Fora disso, pergunte.**
  - Avise, troque só pelo tempo necessário e volte, conferindo em `youtube.com/account`.
  - Se a tarefa não está autorizada e o dono não responde, não troque.
- [ ] Anote, em `youtube.com/account`, a conta Google e o canal ativo antes de criar: é para eles que você volta.
- [ ] Trabalhe numa **aba nova** e feche no fim as abas que abriu.
- **Requisito da conta:** "adicionar outros canais à conta" é recurso **avançado** (answer/9890437, lida em 08/12/2026).
  Se a opção de criar canal não aparecer, comece o diagnóstico por aí.

## 1. Criar
Passos oficiais para canal com outro nome (answer/1646861, lida em 08/12/2026): lista de canais › criar um canal novo ›
criar um canal com o nome de uma empresa ou outro nome, o que cria uma **conta de marca** nova. Na prática:
1. Abra `youtube.com/channel_switcher` (a lista de canais) e clique em **Criar um canal**.
2. **Digite o nome.** O YouTube preenche o handle e mostra se está livre. **Confira a grafia do handle no diálogo antes
   de criar:** num caso real, o diálogo propôs uma grafia diferente da aprovada. Handle diferente do aprovado: use
   uma variação só se o pedido aceitou isso por escrito e não houver colisão (`references/marca.md` §1). Senão,
   **pare**.
3. **Não use o "Selecionar imagem" do diálogo.** Ele abre o seletor do Google, e o único campo de arquivo da página é o
   de upload de vídeo. A foto entra depois, no Studio (§2).
4. **O diálogo avisa que "Criar" aceita os Termos do YouTube.** Só com pedido escrito que diga para criar (ex.: "crie o
   canal na conta logada"). Sem ele, pare e pergunte.
5. Isso cria uma conta de marca nova na mesma conta Google. Uma conta de marca que já tem canal não cria outro.
6. **O canal recém-criado vira o canal ativo do youtube.com** (observado em todas as criações feitas com este método).
   - Se o dono estiver com o telefone à mão, **verifique já** (§4): assim a troca de canal acontece uma vez só.
   - Se depois de "Criar canal" aparecer um "Selecione um canal" (aconteceu duas vezes, uma delas sem o canal novo na
     lista, embora ele já existisse): confira pela página pública `/@handle` se o canal existe e escolha o canal
     principal para voltar.
   - Depois, volte ao canal principal (se o dono não tem outro canal, não há para onde voltar: só confira que o ativo
     é o novo). Personalização e configurações (§2 e §3) se fazem pela URL do canal no Studio, sem depender do canal
     ativo.
7. Anote o ID (`UC…`), tirado da URL do Studio, no `canal/00-LEIA-ME.md`, no `marca/textos.md` e no `tasks/todo.md`.
   Copie, nunca digite.

**Canal pessoal ou conta de marca:** o canal pessoal é o da própria conta Google; a conta de marca é um canal com outro
nome dentro dela, que aceita gerentes sem dividir a senha (answer/1646861). Quem quer o canal com o próprio nome pode
usar qualquer um dos dois: a escolha é do dono.

**Nome:** num caso real, o nome recomendado no portão passou quando o dono pediu "crie" sem trocá-lo, e isso
valeu como aprovação. Se o dono não citou o nome, **não delegou a escolha** e há mais de uma opção na mesa, pergunte.
Com o nome delegado por escrito, você escolhe; se o handle do escolhido colidir na hora, pode passar ao 2º candidato já checado,
registrando o porquê ("Nome trocado: pare" vale para o nome que o dono aprovou).

## 2. Personalização (Studio › Personalização / Customization)
- **Onde:** `studio.youtube.com/channel/<UC…>/editing/images` ou `/editing/profile` (caminhos observados em 11/2026).
- **Envio:** ache os campos de arquivo escondidos e mande o arquivo pela ferramenta de envio de arquivo do navegador.
  Não clique no botão, que abre o seletor do sistema. Depois clique em **Concluído (Done)** em cada recorte.
- **Perfil:** foto (avatar 800×800); banner (2560×1440, a versão **sem** guia); marca d'água (150×150 transparente,
  exibição "Fim do vídeo"); descrição (a do `marca/textos.md`, até 1.000 caracteres).
- Clique em **Publicar**; o botão fica desativado quando salvou. Tamanhos e limites em `references/marca.md` §3.
- **Aba congelada:** numa criação real, a aba travou no meio da descrição ("página ocupada") e perdeu o banner e a
  foto; a causa provável é o navegador congelar a aba quando a janela fica em segundo plano. Mantenha a janela na
  frente e, antes de Publicar, confira que foto, banner e marca d'água continuam lá.
- **Links:** só com destino real. Vazio é melhor que link quebrado, e link clicável é recurso avançado.
- **E-mail de contato:** é dado pessoal. Só o dono preenche.
- **Layout:** o vídeo de destaque para não inscritos e as seções (playlists) entram depois que houver vídeos.
- **Conferência:** abra `https://www.youtube.com/@<handle>` e confira nome, avatar, banner e descrição na página
  pública. Sem login, a `og:description` da página dá a descrição salva (uma quebra de linha invisível no fim, +1
  caractere, não é erro).

## 3. Configurações (Studio › Configurações / Settings)
| Onde | O quê | Como fica |
|---|---|---|
| Canal › Informações básicas | **País de residência** | **Só o dono preenche.** É a base da qualificação para o YPP (answer/2976814, lida em 08/12/2026). A aba Sobre pública mostra esse país |
| Canal › Informações básicas | Palavras-chave do canal | A linha do `marca/textos.md` (até 500 caracteres) |
| Canal › Configurações avançadas | Público | **"Não, definir este canal como não destinado a crianças"** quando o público principal não é infantil. A declaração é obrigatória (COPPA/FTC, answer/9527654); os critérios para decidir estão em answer/9528076 (assunto, público-alvo, personagens, linguagem). Se o canal for **feito para crianças**, ou se houver dúvida, pare e leve ao dono: nos vídeos saem comentários, sino de notificação, marca d'água, cards e telas finais e anúncios personalizados; no canal, a aba Posts e as assinaturas |
| Canal › Configurações avançadas | **Dublagem automática** | Vem ligada para quem é qualificado, com a opção de revisar as dublagens antes de publicar (answer/15569972, lida em 08/12/2026). Proponha, o dono decide, e registre no `05`. Sem resposta, deixe desligada (ligar depois é reversível). Pode não estar disponível para todo canal |
| Padrões de upload | Visibilidade | **Privado**, para nada nascer público |
| Padrões de upload | Idioma do vídeo, do título e da descrição | A variante do país (ex.: Inglês (Reino Unido) ou Inglês (Estados Unidos)) |
| Padrões de upload | Categoria | A dos líderes, pelo campo `categories` do `info.json` (o Studio mostra o nome traduzido) |
| Padrões de upload | Comentários | Ativados, moderação **Básica**. "Reter todos" mata o diálogo com o público |
| Padrões de upload | Descrição e tags padrão | O rodapé fixo e as tags do `marca/textos.md` |
| Permissões | Gerentes | Editor ou Gerente pela conta de marca, nunca proprietário. Decisão do dono |
| Comunidade | Palavras bloqueadas | A lista do `marca/textos.md` |

Em cada aba, espere "Configurações salvas". Depois, recarregue a página e leia o valor de volta.

**Os campos do diálogo** (observados em 12/2026):
- A descrição padrão dos Padrões de upload é um `TEXTAREA`: leia por `.value` (o `innerText` volta vazio e faz parecer
  que o texto não entrou). Antes de inserir de novo, confira por `.value`. DIV editável se lê por `innerText`.
- Tags e palavras bloqueadas: clique no campo e digite os termos separados por vírgula, com uma vírgula no fim. Cada
  termo vira um chip; confira os chips antes de salvar.
- O contador do Studio conta o emoji como 1 caractere (o JavaScript conta 2).
- Os menus (visibilidade, categoria, idiomas) abrem uma lista: ache a opção e clique nela pela referência.

## 4. Verificação: antes do 1º upload
**O que cada nível libera** (answer/9890437, lida em 08/12/2026):

| Nível | Como se obtém | Libera |
|---|---|---|
| Padrão | Criar o canal (sem advertência ativa) | Upload de vídeos e Shorts (com limite diário), playlists, **aba Posts** |
| Intermediário | **Telefone** | Vídeo de mais de 15 min, **thumb personalizada**, live no computador, podcast |
| Avançado | Telefone antes; depois, **histórico** do canal e da conta, **ou** identidade (documento ou vídeo) | Recurso de Content ID, live incorporada, **solicitar monetização**, links clicáveis na descrição do longo e nos posts, **vídeo relacionado em Shorts**, **fixar comentário**, upload por RSS, links clicáveis nos detalhes do canal, **capítulos**, **adicionar canais à conta**, **teste A/B**, recursos multi-idioma |

**O que aconteceu em casos reais:**
- Num canal, a 1ª verificação por telefone caiu em outro canal, porque o canal ativo do youtube.com era outro; foi
  preciso refazer. Os avançados vieram depois, pela selfie em vídeo pedida no app do celular. Leituras de "Ativado"
  feitas em páginas abertas por `/video/<id>/edit` não provaram nada (§7).
- Noutro canal, antes da verificação, os links `https://` deixavam a descrição inválida (borda vermelha, sem mensagem)
  e a thumb personalizada era recusada; link `youtu.be` passava. Depois do telefone, os três níveis ficaram "Ativado"
  em cerca de um minuto, sem selfie daquele canal [INFERÊNCIA: histórico da conta, ou selfie feita antes na mesma
  conta]. Na mesma manhã funcionaram a thumb, os links, o vídeo relacionado e a aba Posts.

**Procedimento** (o dono passa o número nesta conversa):
1. Troque o canal ativo em `youtube.com/channel_switcher` para o canal novo e confira em `youtube.com/account`. O
   `youtube.com/verify` verifica o canal **ativo** do youtube.com, não o que está aberto no Studio.
2. Abra `youtube.com/verify` › SMS › país › **o número que o dono passou nesta conversa** › Avançar.
3. **O código de 6 dígitos quem digita é o dono.**
4. Confira em Studio › Configurações › Canal › **Qualificação para recursos (Feature eligibility)**, entrando pela URL
   do canal: intermediários e avançados.
5. Volte o canal ativo ao canal principal e confira em `youtube.com/account`.

**Regras da verificação:**
- Cada número verifica no máximo **2 canais por ano** (answer/171664, lida em 08/12/2026). "Este número está associado
  a muitas contas" quer dizer: peça outro número.
- **O número nunca vai para arquivo**, nem para memória, tarefa ou log. Não existe "número de sempre".
- **Vídeo de mais de 15 min enviado antes da verificação** falha (erro visto: "Processamento interrompido – O vídeo é
  muito longo") e tem de ser reenviado depois de verificar (answer/71673). Excluir o rascunho pede OK.
- **Avançados por documento ou vídeo** e a **verificação em 2 etapas**, que o YPP exige (answer/72851), são do dono.

## 5. Divulgação de IA: decisão do canal
**Página oficial** sobre conteúdo alterado ou sintético (answer/14328491, lida em 08/12/2026). O campo fica nos
detalhes do vídeo, em "Mostrar mais" (no Studio em português, observado em 11/2026, com os seletores
`VIDEO_HAS_ALTERED_CONTENT_YES` e `VIDEO_HAS_ALTERED_CONTENT_NO`).
- **Obrigatório** quando há conteúdo realista que: faz uma pessoa real parecer dizer ou fazer o que não fez; altera
  filmagem de evento ou lugar real; gera uma cena realista que não aconteceu; cria música que é o foco do vídeo.
- **Isentos**, entre os exemplos da página: gerar ideias; criar legendas; clonar a própria voz para narração ou dublagem.
  Releia a lista completa no dia antes de decidir um caso.
- **Declarar não limita o público nem a qualificação para ganhar dinheiro.** Omitir de forma recorrente pode levar a
  rótulo manual, penalidades, remoção ou suspensão do YPP.
- **Narrador sintético que não é a voz do dono:** a página não tratava desse caso na leitura de 11/2026; releia.

**Exemplos de decisão** (hipotéticos, pela leitura de 11/2026; confira no dia):

| Caso | Decisão | Motivo |
|---|---|---|
| Cenas de IA fotorrealistas de lugares ou eventos reais | **Sim** | Cena realista de lugar e evento reais |
| Animação claramente irreal, com voz sintética que não imita ninguém | **Não** | Conteúdo claramente irreal; voz que não imita ninguém |

Recomendação desta skill: uma linha "Como fazemos" na descrição do canal, nos dois casos.

**Como ler os exemplos:** o que leva ao "Sim" é **cena realista gerada** (lugar, evento ou pessoa) ou alteração de
filmagem real. Voz sintética que não imita ninguém, sozinha, não leva ao "Sim". Então: imagens reais licenciadas
(arquivo, agência, filmagem própria) + voz sintética que não imita ninguém = mesmo caso do exemplo "Não".

**Canal novo:**
1. Classifique o conteúdo pela página do dia.
2. **Caso igual a um dos exemplos:** siga o exemplo, confirme na página do dia e registre.
3. **Caso novo** (pessoa real, voz que imita alguém, música de IA como foco, dúvida se o render "parece real"): leve a
   citação da página ao dono e siga com o resto do trabalho enquanto ele decide.
4. Escreva a decisão e o motivo no `canal/05-configuracoes-youtube.md`.
5. Nunca remova os metadados C2PA dos arquivos.

## 6. Fatos oficiais conferidos em 08/12/2026
Esta tabela é o mapa. **Antes de decidir com base numa linha, reabra a página no dia** e anote a data no `fontes.md`.
As páginas da Ajuda não mostram data de atualização. Ajuda: `support.google.com/youtube/answer/<número>`; API:
`developers.google.com/youtube/v3/docs/videos` e `/channels`.

| Tema | O que a página diz | Fonte |
|---|---|---|
| YPP (anúncios), hoje | 1.000 inscritos + 4.000 h qualificadas em 12 meses, ou 1.000 + 10M de views qualificadas de Shorts em 90 dias; exige verificação em 2 etapas; análise em cerca de 1 mês; contestação em até 21 dias; novo pedido 30 dias depois da recusa (90 nas seguintes). Horas de Shorts no feed de Shorts não contam para as 4.000 h | 72851 |
| YPP a partir de 01/02/2027 (para quem entra) | 8.000 h qualificadas em 365 dias, ou 20M de views qualificadas de Shorts em 90 dias, mais 1.000 inscritos. Quem já está no YPP não é afetado. Os termos novos têm de ser aceitos no Studio até 31/01/2027 | 12843009 |
| Canal ativo, a partir de 01/02/2027 | 1.000 h em 365 dias, ou 1M de views de Shorts em 90 dias, ou 2 longos ou 5 Shorts a cada 90 dias | 12843009 |
| YPP ampliado (apoio dos fãs) | 500 inscritos + 3 uploads públicos válidos em 90 dias + 3.000 h qualificadas em 12 meses (ou 3M de views qualificadas de Shorts em 90 dias) → assinaturas, Super Chat e Super Stickers, Super Thanks, Jewels e presentes, Shopping. Brasil, Reino Unido e EUA estão na lista | 13429240 |
| Hype | Canais com 500 a 500 mil inscritos, nos países da lista (Brasil, Reino Unido e EUA estão) | 15509925 |
| Níveis de recursos | Tabela do §4 | 9890437 |
| Telefone | No máximo 2 canais por número por ano | 171664 |
| Vídeo de mais de 15 min | Exige verificação; o enviado antes tem de ser reenviado depois | 71673 |
| Teste A/B de título e thumb | Até 3 variações; vence a de maior tempo assistido; termina em até duas semanas; só no Studio do computador; recurso avançado | 16391400 |
| Vídeo relacionado em Short | Recurso avançado; o vídeo indicado tem de ser público ou não listado, do seu canal | 14075157 |
| Aba Posts | Não existe em conta supervisionada, em canal feito para crianças e na Alemanha | 9409631 |
| Links | Link clicável na descrição de longo e em post é avançado. Em Shorts, URL na descrição e nos comentários não é clicável | 9890437, 13748639 |
| Capítulos | O 1º em 00:00; pelo menos 3, em ordem crescente; mínimo de 10 s cada; recurso avançado | 9884579 |
| Título e descrição do vídeo | Título até 100 caracteres; descrição até 5.000; sem `<` e `>` | 57404; API (videos) |
| Tags | Até 500 caracteres no total; o espaço entre tags conta, e tag com espaço conta como se tivesse aspas | API (videos) |
| Descrição e palavras-chave do canal | Descrição até 1.000 caracteres; palavras-chave até 500 | API (channels) |
| Hashtags | Com mais de 60, o YouTube ignora todas; até 3 aparecem | 6390658 |
| Handle | `references/marca.md` §1 | 11585688, 15920820 |
| País de residência | Configurações › Canal › Informações básicas; base da qualificação para o YPP | 2976814 |
| Feito para crianças | Declaração obrigatória (COPPA/FTC), no canal ou por vídeo | 9527654 |
| Dublagem automática | Ligada por padrão para quem é qualificado; revisão manual opcional | 15569972 |
| Conteúdo sem autenticidade | "Generic or Repetitive Content" (aparência de template, produção em massa); "Reused content" avalia o canal como um todo; "AI Personas Related to Sensitive Topics" não monetiza | 1311392 |
| Desinformação médica | Proíbe conteúdo que contradiz a orientação da autoridade de saúde local sobre doenças e substâncias específicas; vale também para descrição, comentário e link externo | 13813322 |
| Encerramento | Proíbe usar, possuir ou criar qualquer outro canal, inclusive os existentes | 2802168 |
| Branding e thumb | Tamanhos em `references/marca.md` §3 | 10456525, 72431 |
| Imposto dos EUA | 0–30% sobre a receita de espectadores dos EUA para quem mora fora, conforme o tratado; sem informação fiscal, até 24% da receita mundial (pessoa física); benefício do tratado pedido até 10/12 de cada ano | 10391362 |
| CTR de impressões | Metade dos canais e vídeos fica entre 2% e 10%; não olhe logo depois do envio; canal ou vídeo com menos de uma semana ou menos de 100 views varia ainda mais | 7628154 |
| Recomendação | Personalizada pelo histórico, curtidas e pesquisas de satisfação ("satisfação, não só tempo assistido") | 16089387 |
| Divulgação de IA | §5 | 14328491 |
| Criar canal | Conta de marca: lista de canais › criar canal com outro nome | 1646861 |

## 7. Operar o Studio sem errar de canal
- **Entre sempre por** `studio.youtube.com/channel/<UC…>/…` e abra os vídeos **clicando na lista**. Um acesso direto a
  `studio.youtube.com/video/<id>/edit` carregou o Studio em nome do último canal usado no navegador (o canal principal
  do dono): a página abria e salvava, mas as listas vinham vazias (seletor do vídeo relacionado, busca da tela final) e
  a "Qualificação para recursos" mostrava a do outro canal. Por dois dias isso foi lido como "recurso propagando".
  **Antes de editar ou de ler qualquer estado, confira `ytcfg.get('CHANNEL_ID')` na página.**
- **Lista vazia sem motivo:** olhe a delegação (cabeçalho `X-YouTube-Delegation-Context`) e a resposta da requisição
  antes de concluir que "está propagando".
- **Aba com página 0×0** (janela minimizada): o `execCommand('insertText')` devolve `false` e a captura de tela falha.
  Abra uma aba nova e entre pela lista do canal.
- **Toda edição** é conferida pelo valor lido de volta e pela página pública (`curl` da `watch?v=` ou do `/@handle`).
- **IDs:** copie do Studio, nunca digite. Confira com `python -I scripts/conferir_videos.py <id> --canal <handle>` (o
  oEmbed responde 200 também para vídeo não listado). Um ID digitado à mão, com uma letra trocada de caixa, já foi
  parar em Shorts publicados.
- **Arquivo acima de 10 MB:** algumas ferramentas de navegador de agente recusam. Use o seletor de arquivos do sistema
  por uma ferramenta de automação da área de trabalho, com a aba do Studio ativa, ou peça ao dono.
- **Posts** (o caminho que funcionou em casos reais):
  1. O "Criar post" do painel do Studio leva a `youtube.com/my_community`, que usa o canal ativo.
  2. Troque o canal ativo para o canal novo.
  3. Abra `youtube.com/@<handle>/posts` e clique na caixa do post.
  4. Insira o texto (`execCommand('insertText')`) e clique em **Postar**. Aparece "Publicado", e o YouTube anexa o
     cartão do vídeo sozinho.
  5. Volte ao canal principal.
  **Quando a aba aparece:** a Ajuda põe a aba Posts entre os recursos padrão, mas, em casos reais, ela só apareceu
  com os recursos avançados ativos [INFERÊNCIA: os casos combinam, nenhum prova a causa]. Canal novo sem a aba: confira
  os avançados antes de concluir que "ainda não chegou".
- **API do YouTube:** só com credencial OAuth criada pelo dono para aquele canal. O pacote não traz nenhuma, e token de
  outro canal nunca serve.
- **Respostas a comentários** (só com pedido escrito): `studio.youtube.com/channel/<UC…>/comments/inbox`. A resposta
  sai em nome do canal da URL, sem trocar o canal ativo.

## 8. Fechar a criação
- [ ] Canal ativo de volta ao canal principal, conferido em `youtube.com/account`. Abas fechadas.
- [ ] **`canal/00-LEIA-ME.md`, seção "Canal criado":** nome, handle, ID, URL, data e o que foi publicado no Studio.
- [ ] O checklist `canal/05-configuracoes-youtube.md` marcado com a data de cada item.
- [ ] **Pendências do dono:** país de residência, verificação em 2 etapas, documento ou vídeo se faltarem avançados, e a
  linha da voz na descrição, se a voz ainda não foi decidida.
- [ ] `tasks/todo.md`, `tasks/lessons.md` e a memória do projeto, se a ferramenta tiver uma.
