# Crescimento: estratégia, lançamento, métricas e monetização

Rótulos deste arquivo: **[Oficial]** página do YouTube, com a data da leitura · **[Dado]** medição do projeto ou de terceiro ·
**[Estrategista]** opinião de especialista · **[Inferência]**. Nos documentos do estudo, use os rótulos de
`references/pesquisa.md` §0.

**Tudo o que é público neste arquivo, só com pedido escrito:** responder, fixar ou curtir comentário, trocar thumb ou
título, cortar vídeo, mexer na tela final, postar e contatar outro canal (SKILL.md, "Pare e pergunte"). Aqui está o que
propor, não o que fazer sozinho.

## 1. O que o YouTube recompensa
- **[Oficial]** A recomendação é personalizada: histórico, curtidas e pesquisas de satisfação, que medem "satisfação,
  não só tempo assistido", comparando você com espectadores parecidos (answer/16089387, lida em 08/12/2026).
- **[Oficial]** O teste A/B de título e thumb escolhe a variação com **mais tempo assistido**, não a de maior CTR
  (answer/16391400).
- **[Oficial]** CTR que cai enquanto as impressões sobem é comum: vídeo com menos impressões costuma ter CTR maior
  (answer/7628154).
- **Regra:** troque título ou thumb só quando **o CTR e as impressões caem juntos** [Inferência sobre as páginas acima].
- **Consequência:** truque de clique perde, e episódio que entrega ganha. As horas tendem a vir de poucos episódios que
  estouram [Inferência]. Trate cada episódio como uma aposta distinta e repita depressa o que acertar.
- **Horário de postagem:** a página oficial não trata do assunto. Não trate horário como alavanca sem dado do próprio
  canal.

## 2. Tese, pilares e diferenciação (modelo: `canal/02-estrategia.md`)
- **Tese em 4 ou 5 pontos, cada um com evidência,** e um **"risco honesto"**. Num nicho real estudado, a maioria dos
  canais tinha nascido no mesmo ano e vários estagnaram com mediana abaixo de mil: copiar o formato não basta.
- **Pilares:** % dos longos × por quê (a mediana da família) × exemplos. **Evite como pilar:** família saturada, a
  assinatura de um concorrente e formato que depende de material com direitos de terceiros (clipes de TV, música).
- **Diferenciação contra cada líder:** tabela "eles fazem × nós fazemos". Os buracos que ninguém ocupa entram aqui.
- **Segmento fixo exclusivo:** um quadro recorrente com nome e com fonte, que nenhum concorrente tem.

## 3. Cadência e duração
**Volume não é estratégia:**
- Num nicho real estudado, quem postava mais não tinha mediana maior: o líder, que postava poucos vídeos por semana,
  tinha mediana muito maior que a de um concorrente que postava vários, e o canal com dezenas de vídeos por semana
  tinha a menor mediana do nicho.
- Mediana mensal engana: no canal de referência de outro estudo, a mediana bruta caiu muito no mês de cerca de um vídeo
  por dia, mas por views/dia os vídeos novos superavam os antigos. Não serve de prova contra volume.
- **Política:** conteúdo com impressão de produção em massa não monetiza, e a avaliação olha o canal inteiro
  (answer/1311392).

**Quem decide:** o dono, com os dados na mão. Exemplo real: num canal, o dono escolheu uma cadência bem mais intensa do
que a sugerida pelo playbook. Seja qual for a proposta, reveja com as horas medidas no piloto.

**Regras:**
- **Segurança:** se, depois de 10 longos, a mediana de views/dia por vídeo cair de forma consistente, ou se a fila baixar
  de 3, volte a uma cadência menor. **Nunca corte qualidade para manter a cadência.**
- **Fila:** um plano real pedia uma fila de longos prontos antes do 1º envio e nunca menos de 3. O dono antecipou o 1º
  episódio; é decisão dele, mas registre a fila e o risco.
- **Capacidade:** meça no piloto as horas por episódio, os caracteres de voz e o custo de nuvem antes de prometer
  cadência na descrição do canal (`calcular.py capacidade`).
- **Sobrou capacidade?** Ela vira um **2º canal** (por exemplo, com o 2º país da validação) depois de uns 60 dias de
  dados. Nunca vira mais volume no mesmo canal.

**Duração:** decisão do dono, com dados; a faixa que funciona muda muito de um nicho para outro. Mais longo só se a
retenção sustentar. O limiar de horas do YPP (§9) puxa a duração para cima, mas não pode virar enchimento
(`calcular.py horas`).

## 4. Lançamento
- **Janela sazonal:** se a família sazonal do nicho é forte, aproveite-a. Sem fila, não force a janela: publicar mal no
  lançamento custa mais que perder a data.
- **Calendário de 90 dias** (`canal/08-calendario-90-dias.md`), com âncoras de datas. Data sensível só como homenagem.
- **Nada sobe antes da verificação por telefone** (`references/studio.md` §4).
- **Cada episódio promete o seguinte** na tela final; quando o seguinte fica público, atualize a tela final do anterior.

## 5. Por episódio: embalagem
- **Título e thumb fechados antes do roteiro** (`references/producao.md` §2).
- **Título** (até 100 caracteres, answer/57404):
  - **Nicho de busca:** o termo do autocompletar primeiro, a promessa depois ("Como regar suculenta (sem apodrecer a
    raiz)").
  - **Nicho de recomendação:** de 45 a 65 caracteres, com o tema forte (o ano, o lugar, o número) nos primeiros 40
    (recomendação desta skill).
  - Nos dois: no máximo 1 palavra em CAIXA ALTA e **nada que o vídeo não entrega**. Sem "salve sua planta em N minutos"
    nem preço sem fonte.
- **Descrição** (até 5.000 caracteres):
  1. ~150 caracteres de topo, que aparecem na busca;
  2. a promessa com a palavra-chave;
  3. capítulos;
  4. fontes, com `https://` só quando os recursos avançados estiverem ativos; antes disso, o endereço sem `https://`;
  5. "Como fazemos";
  6. o próximo episódio e a playlist;
  7. **no máximo 3 hashtags** (o YouTube mostra até 3; com mais de 60, ignora todas, answer/6390658).
- **Tags:** de 12 a 20, específicas (recomendação desta skill), dentro dos 500 caracteres da API. Tag fora do tema é
  spam (um concorrente estudado usava tags de outro gênero de vídeo).
- **Capítulos** [Oficial, answer/9884579]: começam em 00:00, pelo menos 3, em ordem crescente, cada um com 10 s ou mais;
  "adicionar capítulos" é recurso avançado. O nome do capítulo é o nome do item, e **um número no rótulo precisa de
  fonte e tem de bater com a narração**: um capítulo real anunciava um tempo muito menor do que o da própria narração.
- **Playlists por série**, cada uma com uma descrição de ~300 caracteres com as palavras do tema.
- **Teste A/B** [Oficial, answer/16391400]: recurso avançado, só no Studio do computador; até 3 títulos ou thumbs; vence
  o maior tempo assistido; termina em até duas semanas. **Anote cada teste numa planilha** (variações, datas, vencedora).
- **Divulgação de IA:** pela regra oficial e pela decisão registrada do canal (`references/studio.md` §5).
- **Conferência:** `python -I scripts/conferir_textos.py --arquivo episodios/epNN-slug/metadados.md`.

## 6. Shorts
O passo a passo está em `references/producao.md` §6. O papel deles: **trazem gente, não horas**. Views de Shorts no feed
de Shorts não contam para as horas de vídeo longo [Oficial, answer/72851]. Meça o Short pelos cliques no vídeo
relacionado e pelos inscritos, não pelas views.

## 7. Comunidade
- **Pergunta fixada** em todo episódio (fixar é recurso avançado) e respostas nas primeiras horas, com o pedido escrito
  do dono ("responda os comentários" é o OK das respostas daquele pedido).
- **Coração** nos relatos pessoais; **correção pública e fixada** quando errar.
- **Episódio com as histórias do público,** lidas com licença pedida a cada autor. Registre os comentários num arquivo do
  canal: vídeo, autor, resumo, resposta e licença.
- **Post na aba Posts** depois de cada episódio público, se o dono confirmar (`references/studio.md` §7). A aba Posts é
  recurso padrão; link clicável no post é avançado; canal feito para crianças não tem posts.
- **Nicho sensível** (saúde, finanças, direito): não peça exame, documento ou dado pessoal nos comentários; resposta
  genérica que encaminha ao profissional; emergência → serviço de urgência; bloqueie os golpes do nicho ("cura",
  "renda extra", contato por mensagem).
- **Colaboração:** procure canais de porte parecido. Os recursos oficiais de colaboração mudam: leia a página no dia.
  Contatar outro canal pede OK do dono.
- **Fora do YouTube:** só onde o público está, com dado que mostre isso. Página e grupo só com permissão do
  administrador; quem cria a página e fala com os administradores é o dono.

## 8. Métricas e regras de decisão
**Base:**
- Compare sempre com a **média do próprio canal**. Referência universal é só pano de fundo.
- **Não olhe o CTR logo depois do envio.** Canal ou vídeo com menos de uma semana, ou com menos de 100 views, varia
  ainda mais [Oficial, answer/7628154].

**Painel:**

| Métrica (Studio) | Leitura |
|---|---|
| Impressões por fonte (Navegação, Sugeridos, Busca), semana a semana | Impressões crescendo em Navegação e Sugeridos são o sinal de saúde |
| CTR de impressões | Metade dos canais e vídeos fica entre 2% e 10% [Oficial, answer/7628154]; compare com o seu canal |
| "Início" (retenção aos 30 s) | Compare com a média do próprio canal |
| Curva de retenção | Quedas na vinheta, antes do minuto 3 e na 2ª metade |
| Duração média por dispositivo | Se a TV for bem maior, teste formatos mais longos |
| Horas em 365 dias | A meta de 8.000 h dá cerca de 667 h por mês |
| Origem: Busca | Critério de canal de busca |
| Views/dia por família | Critério de canal de recomendação |
| Inscritos e comentários por mil views | Vínculo e pauta |

**Metas iniciais** [Hipótese, a calibrar com os 10 primeiros vídeos; exemplos de partida]:
- Canal de recomendação: CTR das primeiras 48 h de pelo menos 6%, e abaixo de 4% testar outra thumb; duração média de
  pelo menos 35%; pelo menos 70% de retenção aos 30 s; views/dia de cada família, depois de 10 vídeos dela, acima da
  mediana do canal.
- Canal de busca: continuar se a busca for a principal origem em pelo menos metade dos vídeos e a retenção aos 30 s
  estiver na média do canal ou acima; sinal de alerta: CTR das impressões de busca abaixo da faixa do canal nos vídeos
  1 a 5.

**Quatro regras** [Inferência sobre regras oficiais]:
1. Episódio que **continua ganhando impressões** de Navegação e Sugeridos depois de 7 a 14 dias: faça uma continuação
   em até 2 semanas e ligue os dois pela tela final.
2. **CTR e impressões abaixo do normal** juntos por 2 semanas: troque a thumb ou o título, ou rode um teste. Só o CTR
   baixo, com impressões subindo: **não mexa**.
3. **"Início" muito abaixo da média,** ou queda na vinheta: corte o trecho no editor do Studio. **Nunca apague e
   reenvie**, porque perde o histórico.
4. **Short com cliques que o episódio perde nos 30 s:** o problema está na abertura do episódio.

**Revisões:**
- **A cada 10 longos:** mantenha as 2 melhores famílias, corte a pior e teste 1 nova.
- **Referência de canal novo** [Dado vidIQ, conferido em 08/12/2026]: entre canais criados no 1º semestre de 2025 que
  publicaram pelo menos 10 longos nos primeiros 90 dias, a mediana de views depois de 30 dias foi de cerca de 180 no 1º
  vídeo, 211 no 5º e 272 no 10º (vidiq.com/research/youtube-first-10-videos-study). Não entre em pânico com os
  primeiros números.

## 9. Monetização
**Degraus** [Oficial, lidos em 08/12/2026; detalhe e fontes em `references/studio.md` §6]:
1. **YPP ampliado:** 500 inscritos, 3 uploads públicos em 90 dias e 3.000 h em 12 meses (ou 3M de views de Shorts em 90
   dias). Libera assinaturas, Super Chat, Super Stickers, Super Thanks, Jewels e presentes, e Shopping.
2. **Receita de anúncios:** 1.000 inscritos e 4.000 h em 12 meses, ou 10M de views de Shorts em 90 dias.
   - **A partir de 01/02/2027, para quem entra:** 8.000 h em 365 dias, ou 20M de views de Shorts em 90 dias.
   - Canal que estreia perto da mudança: **planeje pelas 8.000 h**. Com 6 min de duração média, são cerca de 80 mil views
     longas no ano (`calcular.py horas --meta 8000 --duracao-media-min 6`).
   - **Rito:** a análise do pedido leva cerca de 1 mês. Depois de uma recusa, o novo pedido sai em 30 dias, e nas recusas
     seguintes em 90. Dá para contestar em até 21 dias.
3. **Sempre:** verificação em 2 etapas na conta Google; recursos avançados ("solicitar monetização"); **canal ativo** a
   partir de 01/02/2027 (1.000 h em 365 dias, ou 1M de views de Shorts em 90 dias, ou 2 longos ou 5 Shorts a cada 90
   dias).
4. **Hype:** canais de 500 a 500 mil inscritos, nos países da lista.

**Mid-rolls:** automáticos com revisão manual, nunca no meio de uma frase.

**Receita própria** cedo, com o canal aprovado pelo dono: lista de e-mail com um brinde; produtos sob demanda;
afiliados, conferindo no dia a tabela oficial de cada programa e país; assinaturas com benefício real.

**Canal como vitrine** (consultório, escritório, curso): o sucesso se mede pelos clientes que chegam pelo canal (pergunte
"como me conheceu?" no atendimento), e o critério de parar muda junto. Afiliado e patrocínio podem bater nas regras do
conselho profissional: confira antes.

**AdSense, formulário fiscal dos EUA, país de residência e contas de afiliado** são do dono.

**Receita:** não projete antes de uns 60 dias de dados próprios.

## 10. Nunca
- sub4sub, inclusive em grupos;
- comprar views ou "promoção" que entrega views;
- grupos de engajamento combinado;
- comentário promocional em canal alheio;
- thumb ou título que o vídeo não entrega;
- IA vendida como foto real;
- tags ou hashtags em excesso ou fora do tema;
- episódio quase idêntico ao anterior;
- ler na íntegra texto de terceiros;
- apagar e reenviar, ou repostar um Short;
- mexer em título ou thumb de vídeo que está crescendo;
- julgar pelas primeiras horas;
- imitar locutor, celebridade ou político;
- arquivo longo e cru, mesmo licenciado;
- música pop comercial;
- serviço de voz sem licença comercial, ou recurso fora dela;
- clonar a voz de alguém sem consentimento escrito;
- estatística sem fonte;
- pessoa real identificável gerada por IA;
- remover os metadados C2PA.
