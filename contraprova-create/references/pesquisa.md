# Pesquisa: do pedido ao portão da ideia

Método usado em estudos reais que viraram canais. Copie o método; os números de cada estudo valem só para ele.
Ferramentas citadas: `scripts/` (comandos completos em `references/ferramentas.md`).

## 0. Regras de evidência (valem para todo documento do estudo)
- **Data e hora da coleta** no topo de cada documento. Cada dado aponta para o arquivo bruto (`dados/<ferramenta>/raw/`),
  e cada URL vai para o `fontes.md` com o horário e o fuso.
- **Rótulos:**

  | Rótulo | Quando usar |
  |---|---|
  | **[FATO]** | Observado direto na fonte |
  | **[CÁLCULO]** | Derivado dos dados |
  | **[ESTIMATIVA]** | Número de terceiro, com o autor citado |
  | **[INFERÊNCIA]** ou **[HIPÓTESE]** | Interpretação nossa, com a evidência dita ao lado |
  | **[NÃO COLETADO]** | Não coletado, com o motivo |

- **"Só snippet"** quer dizer que a página não abriu (403, 429) e o dado veio do resumo da busca. Abra a página antes de
  citar em público.
- **Mediana, não média.** Compare vídeos de idades diferentes por views/dia, lembrando que o pico de lançamento infla
  os novos. Meça também a concentração: que % das views está no top 10.
- **Ausência de evidência não é prova.** "Não achamos canal desse formato com audiência em 8 buscas" não quer dizer que
  ele não exista.
- **Diga quais canais entraram em cada número.** Num caso real, a tabela de famílias saiu sem alguns dos canais da
  pasta e sem avisar; com todos, a mediana da família que sustentava uma estratégia caiu para menos da metade. As
  ferramentas listam os canais que entraram: copie a lista para o texto.
- **Conte pelos arquivos, nunca pelo pedido.** Num caso real, um relatório deu quase todos os vídeos pedidos como
  completos, mas só pouco mais da metade tinha `info.json`, porque o HTTP 429 da legenda abortou os outros. Se a coleta
  falhou em parte, diga quantos vieram.
- Todo relatório começa com **"Achados que mudam o plano"** e termina com **"O que não foi coletado"**.
- **Pasta do estudo:** criada com `scripts/novo_estudo.py` numa pasta de trabalho combinada com o dono, com o espaço
  livre conferido (vídeo e render ocupam dezenas de GB). Nunca numa pasta de segredos nem só na pasta temporária.

## 1. A premissa do pedido vem primeiro
Antes de planejar, confira o que o pedido dá como certo. Em estudos reais, isso mudou o plano mais de uma vez:

| Premissa | O que era | Como se descobriu |
|---|---|---|
| "O canal de referência é em inglês" | Era de outro idioma. Os títulos em inglês eram tradução automática do YouTube, e boa parte dos vídeos tinha dublagem automática | `language` no `info.json`, o país na aba Sobre e as faixas de áudio (o `catalogo_canal.py` conta os dublados) |
| "Use a skill X" | Não existia com esse nome; existia outra parecida | Listagem das skills instaladas |
| "A ferramenta usa o programa Y" | Usava outra tecnologia | O README do repositório |
| "O canal monetiza" | O botão **Seja membro** prova que o canal está no YPP, no mínimo no nível ampliado, e prova assinaturas, **não receita de anúncios**. Anúncio no player também não prova receita, porque o YouTube exibe anúncio fora do YPP | Página do canal no navegador |

**Sinal de assinatura:** em 12/2026 o marcador do botão Seja membro já não aparecia no HTML público (sem login) da
página do vídeo, nem em canal grande que tem o botão. Sem login, o sinal fica [NÃO COLETADO]; confira o botão no
navegador, na página do canal, se precisar dele. Receita de anúncios de terceiro é sempre [INFERÊNCIA].

**Sinal de IA declarada:** o rótulo de IA aparece na página pública do vídeo, sem login (em inglês, "Sounds or visuals
were altered or fully generated", observado em 12/2026). Dá para contar quantos concorrentes declaram IA, um dado útil
para o ponto cego "transparência sobre IA" (§6).

Se a premissa cai, escreva isso no topo do relatório, em "Achados que mudam o plano", e ajuste a pergunta. Exemplo: "o
canal em inglês" vira "qual é o equivalente, para o público que fala inglês, do que esse canal faz no idioma dele?".

**Também na premissa:**
- **A marca da referência é uma pessoa** (rosto, história de vida, um parente)? Então o formato não se copia. Uma
  persona sintética fingindo ser alguém é biografia inventada (`references/marca.md` §2) e, em tema sensível, cai em
  "AI Personas Related to Sensitive Topics", que não monetiza (answer/1311392, lida em 08/12/2026). Leve isso ao portão
  da ideia.
- **O tema é sensível** (saúde, finanças, direito, notícias, política, crianças)? Leia no dia a política específica do
  YouTube (em saúde, a de desinformação médica, answer/13813322: conteúdo que contradiz a orientação da autoridade de
  saúde local sobre doenças e substâncias, inclusive em descrição, comentário e link) e marque no relatório.
- **O criador tem registro profissional** (nutricionista, médico, advogado, contador, consultor financeiro)? As regras
  do conselho de classe do país sobre publicidade, promessa de resultado, antes e depois, patrocínio e atendimento
  on-line, e a lei de proteção de dados (dado de saúde é sensível), entram no relatório e no portão. Você lista os
  pontos; quem confirma com o conselho é o profissional.
- **Qual é o objetivo do canal?** Receita do próprio YouTube, vitrine de serviço (consultório, escritório), produto
  próprio (curso, livro) ou informação. O objetivo muda o critério de sucesso e o de parar.
- **O canal usa obra de terceiros** (jogo, filme, série, música, gravação de outro criador)? Leia no dia a política de
  vídeo do dono da obra **antes** do portão da ideia, e trate a gravação de outro criador como obra dele (só licença
  CC BY do próprio autor ou permissão escrita). Num caso real, um projeto narrado sobre material de terceiros caiu
  aqui: a política do dono da obra vetava a combinação editada de cenas e só tolerava uso não comercial.
- **"Igual ao canal X"** nunca quer dizer traduzir ou refazer os roteiros, receitas ou vídeos dele: isso é reuso e obra
  de outro. Versão licenciada só com contrato escrito do dono da obra (contatar outro canal pede o OK do dono).
- **Saídas honestas quando a marca da referência é uma pessoa,** para levar ao portão: (a) o próprio criador, ou a
  família dele, em vídeo, com a história real (módulo "quem aparece em vídeo", ainda não testado em canal real); (b) um
  formato sem rosto que não finge ser ninguém (narrador em "nós"); (c) uma versão licenciada pela referência.

## 2. Canal de referência (quando o pedido traz um)
**Ferramenta:** `python -I scripts/catalogo_canal.py NomeDoCanal --saida <estudo>/dados/referencia --sobre` (sem `@`
no PowerShell, ou entre aspas simples). Ela faz a coleta abaixo, sem baixar vídeo, e os itens 1 a 6 da análise.
- **Só o nome de exibição:** peça o link ao dono, ou procure (`yt-dlp --flat-playlist -J "ytsearch10:<nome>"`, campos
  `channel` e `channel_id`) e confirme com ele se houver homônimos.
- **Canal com centenas de vídeos:** comece com `--max 200` (os mais recentes) e diga o recorte no relatório.

**O que o pedido cobre:** o pedido de estudar o canal cobre os **metadados públicos** (listagens, `info.json`, thumbs,
legendas, comentários). **Pedem OK**, com nome, origem e tamanho: baixar vídeo ou trecho de vídeo (por exemplo, os 75 s
dos hooks) e atualizar o yt-dlp.

**Comandos, se precisar coletar à mão** (yt-dlp; na versão de 08/2026 o `--playlist-end` saiu do `--help`, e a forma
documentada é `-I`):
- Abas `@<h>/videos`, `/shorts`, `/streams` e `/playlists`: `yt-dlp --flat-playlist -J <url>`.
- Cada vídeo: `yt-dlp --skip-download --write-info-json --write-thumbnail --sleep-requests 0.5 -o "raw/info/%(id)s.%(ext)s" <url>`.
  Traz título original, data e hora, duração, views, likes e comentários exatos, tags, descrição, capítulos e faixas de
  áudio.
- **Hook dos 6 maiores** (com OK para o trecho de vídeo): legenda automática dos primeiros 50 s numa passada só de
  legenda (`--skip-download --write-auto-subs --sub-langs "<lang>-orig" --sleep-subtitles 5`), trecho com
  `--download-sections "*0-75"` e quadros a cada 5 s com ffmpeg (`-vf fps=1/5,scale=320:-1,tile=5x3`).
- **Comentários top:** `--write-comments --extractor-args "youtube:max_comments=40,all,0,0;comment_sort=top"`.
- **Aba Sobre** (data de criação, país, links): `--sobre` da ferramenta ou o navegador.

**Análise** (o `resumo.md` da ferramenta traz 1 a 6 prontos):
1. Dados do canal: tabela item × valor × fonte e confiança.
2. Top 10 e concentração (% das views no top 10; média e mediana).
3. Mês a mês: n, média, mediana e duração. Views/dia dos primeiros contra os últimos, para separar crescimento de
   estagnação (a mediana bruta de um mês recente engana: os vídeos antigos tiveram mais tempo).
4. Famílias de título com mediana (`familias.py`). Veja se o canal abandonou a melhor.
5. Hook, CTA (na descrição, falado, fixado e respostas do dono), frequência, horário e duração.
6. Monetização visível: tabela sinal × resultado × confiança.
7. Hipóteses de crescimento, cada uma amarrada a uma evidência.
8. Pontos cegos observados.
9. O que não foi coletado.

## 3. País e idioma
**Ferramenta:** `python -I scripts/validar_pais.py --config mercados.json --saida <estudo>/dados/validacao` (modelo:
`assets/exemplos/mercados.json`).

**Sem canal de referência, ou com referência em outro idioma:** rode o **autocompletar antes** (§4), no idioma-alvo.
As consultas de cada mercado saem das sugestões reais daquele mercado, com o vocabulário local (num nicho de plantas
de interior, "potting compost" no Reino Unido, "potting mix" na Austrália e "potting soil" nos EUA). Registre de onde
veio cada consulta.

**Mercado já fixado pelo criador:** quando a voz, o rosto ou o registro profissional dele já fixam o idioma e o país
(um profissional só pode atuar onde tem registro), registre isso e encurte a etapa: compare só o que ainda está em
aberto.

**Título sem país** (comum em muitos nichos): o filtro por título não separa os mercados. Use o mesmo
filtro de nicho em todos, compare o que cada `gl`/`hl` devolve e leia o país dos canais com hit
(`concorrentes.py --sobre`). A decisão pesa mais o RPM líquido e o dialeto.

**Validação por busca:**
1. Para cada país candidato, 4 ou 5 buscas com as fórmulas de título adaptadas, uploads "deste ano", 40 resultados, com
   o `gl` e o `hl` do próprio país (a ferramenta faz isso; um estudo antigo usou `gl=US` para todos e errou).
2. **Defina o filtro de relevância do nicho e anote-o:** duração mínima do formato e o termo do nicho no título. Por
   país: vídeos relevantes, **mediana**, vídeos com 100 mil views ou mais, canais distintos com hit e **canais pequenos
   (menos de 15 mil inscritos) com hit**. Canal pequeno com hit é o sinal de que há espaço.
3. Veja quem concentra os hits (num caso real, poucos canais tinham a maior parte dos hits de um país).
   - **Conte quantos canais ficaram sem inscritos** (a ferramenta mostra). Sem o número, o canal não entra em "pequenos
     com hit", e "nenhum canal pequeno com hit" pode ser falta de dado.
   - **Abra por consulta** antes de dar nota (a tabela "Por consulta" do `resumo.md`): uma fórmula genérica demais
     pode puxar outro nicho inteiro.
4. **Limitações a registrar:** a busca é personalizada e sai do IP desta máquina; 4 ou 5 buscas são amostra, não censo;
   as views não estão normalizadas pela idade; as contagens da listagem vêm arredondadas; o RPM não foi medido.

**Títulos traduzidos:** a busca e a listagem do yt-dlp devolvem títulos **traduzidos para o inglês**. A ferramenta
troca cada título pelo original (oEmbed) antes de filtrar. Vale para qualquer leitura de título vinda de busca: num
caso real, sem a troca, um país saiu com bem menos vídeos relevantes e uma mediana muito abaixo da real.

**Dinheiro por país, sempre líquido:**
- RPM e CPM por país são **[ESTIMATIVA]** de terceiros, e as fontes divergem de 2 a 4 vezes. Anote a faixa e quem
  estimou. O YouTube não publica RPM.
- **Retenção de imposto dos EUA** (answer/10391362, lida em 08/12/2026): quem mora fora dos EUA tem de 0% a 30% retidos
  sobre a receita de espectadores dos EUA, conforme o tratado do seu país com os EUA. Sem as informações fiscais, a
  retenção pode chegar a 24% da receita mundial (conta de pessoa física). O benefício do tratado se pede até 10 de
  dezembro de cada ano. Confira o país de residência do dono na lista de tratados do IRS no dia.
  - Para um canal mirado nos EUA, desconte a retenção antes de comparar países: `calcular.py rpm`. Num canal que ainda
    não existe, a fatia de receita dos EUA (`--fatia-eua`) é [HIPÓTESE] pelo mercado-alvo: rode 2 ou 3 valores e
    mostre a faixa.
  - **Nunca presuma** o país de residência nem o tipo de conta do AdSense. Pergunte ao dono; a taxa exata é com o
    contador.
- **Não projete receita** antes de cerca de 60 dias de dados do próprio canal no Studio, filtrados por geografia.

## 4. Demanda: autocompletar
- **Endpoint:** `https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&gl=<gl>&hl=<hl>&q=<semente>`.
  `ds=yt` dá o YouTube; sem ele, vem o Google. A resposta é JSON.
- **Sementes:** as do nicho, mais as genéricas ("how to…", "como…"); cada semente com o alfabeto inteiro; um conjunto
  por país.
- **O que ele mede:** **proxy de popularidade, não volume**. Mostra o que as pessoas digitam. Use para escolher palavras
  e comparar temas, nunca para estimar audiência.
- **Ruído:** marque os falsos positivos (em inglês, numa semente de plantas de interior, "plant" pode puxar "power
  plant" ou o jogo "Plants vs. Zombies").
- **Categoria nunca conta a própria semente:** uma categoria "luz" contaria todas as sugestões da semente
  "low light houseplants". A ferramenta conta só o trecho depois da semente e avisa quando uma regex casa com a semente.
  Leia por semente: sugestões únicas, consultas vazias e as 10 da semente pura.
- **Sinal de alerta:** sugestões como "<nicho> ai" ou "fake" mostram que o público já percebe o padrão de IA no nicho.
  A ferramenta lista esses termos (desligue com `--sem-ia` quando o nicho é sobre IA).
- **Fontes bloqueadas:** o Google Trends costuma dar HTTP 429 para acesso automatizado. Abra-o num navegador de verdade
  e leia a tabela acessível do gráfico (espere carregar, cerca de 30 s); salve o resumo em `dados/trends/` ou marque
  [NÃO COLETADO]. Volume de ferramentas pagas (Ahrefs, Semrush, Keyword Planner) só se o dono tiver acesso.
- **Ferramenta:** `python -I scripts/autocompletar.py --mercado us:en --mercado br:pt-BR --semente "how to save a" --categorias cat.json --saida <estudo>/dados/autocompletar`
  (modelo de categorias: `assets/exemplos/categorias.json`).

## 5. Concorrência
**Ferramenta:** `python -I scripts/concorrentes.py canalA canalB … --sobre --saida <estudo>/dados/concorrentes --stop-extra "<palavras do nicho>"`.
Faz a tabela, o lift e os números de abertura; com `--sobre`, lê país e data de entrada da aba Sobre. **Canais que não
são em inglês:** acrescente `--lang <idioma> --palavras-unicode` (ex.: `--lang pt`). Sem isso, os títulos vêm
traduzidos para o inglês, e as regex de família no idioma original deixam de casar sem dar erro. Rode cada idioma numa
pasta.

**Lista:** buscas do nicho, os canais dos hits da validação, os líderes e os pequenos recentes.

**Por canal:**
- Uploads com datas aproximadas (`youtubetab:approximate_date`); por isso a frequência sai como [ESTIMATIVA].
- Datas exatas dos últimos 15: RSS `https://www.youtube.com/feeds/videos.xml?channel_id=<UC…>`.
- Aba Sobre: `curl -s -A "Mozilla/5.0" -H "Accept-Language: en-US" https://www.youtube.com/@<h>/about`. No PowerShell
  5.1, `curl` é apelido do `Invoke-WebRequest`: use `curl.exe`.

**Tabela:** canal, inscritos, vídeos, Shorts, desde quando, uploads por semana nas últimas 12, mediana, mediana das
últimas 12 semanas, duração mediana e top 10 = % das views.

**Detalhe dos líderes, 20 a 25 vídeos, em duas passadas**, para que um 429 na legenda não derrube os metadados:
```
yt-dlp -i --skip-download --write-info-json --write-comments --extractor-args "youtube:max_comments=30,all,0,0;comment_sort=top" --write-thumbnail --convert-thumbnails jpg --sleep-requests 1 -o "detalhe/%(id)s.%(ext)s" -a detalhe/ids.txt
yt-dlp -i --skip-download --write-auto-subs --sub-langs "<lang>-orig" --sub-format vtt --sleep-subtitles 5 -o "detalhe/%(id)s.%(ext)s" -a detalhe/ids.txt
```
`<lang>` é o idioma dos canais (`en`, `pt`, `es`…). Depois, conte os `*.info.json` e os `*.vtt` contra o `ids.txt` e
anote quantos chegaram.

**Leitura de cada líder:** hook, narrador (1ª pessoa ou não), fórmulas de título, descrição (tamanho, links),
capítulos, tags, thumb (cor, texto, seta), respostas do dono nos comentários top e a **categoria** (campo `categories`
do `info.json`, que vai para os padrões de upload).

**Folha das thumbs dos concorrentes:** `folha_contato.py --modo concorrentes` (base para escolher uma cor que se
destaque no feed, `references/marca.md` §3).

**Limites da coleta:** no máximo 2 coletas do yt-dlp ao mesmo tempo; com mais, o YouTube passa a pedir "Sign in to
confirm you're not a bot". No 1º "not a bot", pare a extração de vídeo e marque [NÃO COLETADO]. **Nunca**
`--cookies-from-browser`: são os cookies da conta do dono, e o IP é o do uso normal dele. Com coleta rodando, não edite
a ferramenta que ela usa (edite uma cópia).

**Releia os números.** Num caso real, quem postava mais não tinha mediana maior: o líder postava bem menos por semana
que um concorrente e tinha uma mediana várias vezes maior. "Qualidade bate volume" saiu daí, não de opinião.

## 6. Famílias de tema e pontos cegos
- **Famílias por regex no título:** n, mediana, máximo, quem domina e a mediana sem o canal dominante, contra a mediana
  geral do nicho. Ferramenta: `python -I scripts/familias.py --dados <listagens> --familias f.json --excluir <canal> --saida …`
  (modelo: `assets/exemplos/familias.json`). O relatório lista os canais que entraram.
- **Lift:** palavras sobre-representadas nos títulos do top 15% e números de abertura mais usados (`concorrentes.py`).
- **Família boa e pouco explorada** é a aposta (mediana alta com poucos vídeos).
- **Abra a família por formato antes de decidir.** Num caso real, uma família escondia formatos com medianas muito
  diferentes entre si. A média da família não diz qual formato fazer. Recorte por formato e por palavra, e veja qual
  canal puxa o número (a coluna "sem o dominante").
- **Família saturada** fica fora dos pilares (muitos vídeos, mediana baixa).
- **Assinatura de um concorrente:** não copie.
- **Pontos cegos:** tabela ponto cego × evidência. Candidatos comuns: zero Shorts; zero resposta aos comentários;
  nenhuma série; nenhuma fonte citada; identidade visual intercambiável; nenhuma transparência sobre IA; regiões ou
  subtemas descobertos; capítulos. **Confira antes de afirmar:** num nicho, capítulo não era ponto cego, porque todos
  os líderes usavam.

## 7. Várias ideias: a matriz
**Ferramenta:** `python -I scripts/matriz.py --csv matriz-nichos.csv --saida <estudo>/dados/matriz` (modelo:
`assets/exemplos/matriz.csv`).
- **Colunas:** id, ideia, nicho, país-alvo, idioma, formato, as 5 notas, a base de cada nota e o tipo da nota. Notas de
  1 a 5 em mercado, concorrência, CPM, dificuldade produtiva e replicabilidade; em concorrência e dificuldade, 5 é o
  melhor. O tipo é "HIPÓTESE ponderada sobre FATOS citados".
- **Saída:** recomendação e 2ª opção, e como combiná-las (a 2ª pode virar série da 1ª, a testar depois do 10º vídeo);
  Shorts como braço da ideia longa, não como canal próprio; **"Não está provado"** e **nenhuma projeção de receita**.
- **Tempo e custo por vídeo:** [ESTIMATIVA] até o piloto medir. Não apresente uma faixa de horas como se fosse medição.

## 8. Regras da plataforma e riscos
- Antes de escrever qualquer regra, abra a página oficial e anote a URL e a data. A tabela de `references/studio.md` §6
  é o mapa, não a prova. O que você "sabe" de plataforma pode estar velho: num caso real, um estudo citou o YPP com
  4.000 h sem a mudança para 8.000 h que vale a partir de 01/02/2027 para quem entra.
- **Conteúdo sem autenticidade** (answer/1311392, lida em 08/12/2026): a seção "Generic or Repetitive Content" pune o
  que parece feito com template e a produção em massa; a seção "Reused content" avalia o canal como um todo. O
  agrupamento de canais parecidos pune o template copiado. Diferenciação real é requisito, não enfeite.
- **Direitos:** só material licenciado ou de domínio público, com uma planilha por episódio (`direitos.csv`). Nunca
  música pop.
- **Risco de portfólio:** canal encerrado proíbe a pessoa de usar, possuir ou criar qualquer outro canal, inclusive os
  que já existem (answer/2802168, lida em 08/12/2026). Um canal novo descuidado põe em risco todos os outros do dono.

## 9. Entregáveis do estudo
| Arquivo | O que tem |
|---|---|
| `relatorio.md` | Achados que mudam o plano, mercado, demanda, concorrência, famílias, matriz, recomendação, riscos, critério de parar e o que não foi coletado |
| `fontes.md` | Cada URL com data, hora e fuso, o método de coleta e o status (FATO, só snippet, 403, 429) |
| `validacao-pais.md` | Tabela por país, leitura e limitações |
| `matriz-nichos.csv` | Notas com base, quando há várias ideias |
| `portao-ideia.md` | A mensagem do portão (SKILL.md, fase 3) |
| `playbook-*.md` | O "como": títulos, thumb, hook, estrutura, cadência, onde vencer e riscos, com a evidência em cada regra |
| `dados/` | Bruto e scripts **dentro da pasta do estudo**, nunca só na pasta temporária |

Depois do portão da ideia, o canal escolhido ganha o pacote `canal/` (modelos em `assets/modelos/canal/`):
**00** LEIA-ME (ordem de leitura, decisões do dono, o que não foi feito) · **01** concorrência · **02** estratégia ·
**03** branding · **04** SEO · **05** configurações do YouTube · **06** estilo de roteiro · **07** design · **08**
calendário de 90 dias · **09** pipeline de produção.

**Árvore** (criada pelo `novo_estudo.py`):
```
<pasta de trabalho>/canal-<slug>/
  relatorio.md  fontes.md  validacao-pais.md  portao-ideia.md  autorizacoes.md  matriz-nichos.csv
  dados/<ferramenta>/ (com raw/ dentro)  dados/scripts/
  canal/00-LEIA-ME.md … canal/09-producao-pipeline.md
  marca/assets/  marca/fonts/  marca/marca.json  marca/textos.md
  producao/  episodios/_modelo/  tasks/todo.md  tasks/lessons.md
```
