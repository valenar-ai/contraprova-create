---
name: contraprova-create
description: "Use para criar um canal novo no YouTube ou estudar uma ideia de canal, com evidência: nicho, país, concorrentes, nome e handle, marca, Studio, lançamento, Shorts, métricas e monetização."
license: MIT. Texto completo em LICENSE.txt.
---

# contraprova-create: da ideia ao canal no YouTube configurado e pronto para crescer

Skill aberta (licença MIT, crédito ao Contraprova) para qualquer criador, nicho, país e idioma, em qualquer formato:
canal sem rosto ou quem aparece em vídeo. Responda no idioma de quem pede; os modelos estão em português e se traduzem
na hora quando o canal ou o dono usam outro idioma.

**Por que o cuidado:** se um canal é encerrado, o YouTube proíbe a pessoa de usar, possuir ou criar qualquer outro canal,
inclusive os que já existem (support.google.com/youtube/answer/2802168, lida em 08/12/2026). Um canal novo descuidado
põe em risco todos os canais do dono.

**Não use para** produzir ou publicar episódios de um canal que já tem rotina e skill de produção própria: use a skill
daquele canal. Esta skill cria essa skill de produção (fase 7).

## Quem decide
O **dono** é quem responde pelo canal: o usuário ou quem ele indicar por escrito (sócio, cliente). O dono decide ideia,
mercado (país e idioma do canal), nome, formato, duração, cadência, voz, dinheiro e publicação. Você pesquisa,
recomenda e executa o que ele autorizou.
- **A dispensa vale para o que ela nomeia.** "Escolha o nome" delega o nome e o handle que sai dele, e nada mais. "Veja
  qual país vale mais a pena" pede pesquisa e recomendação, não delegação.
- **"Não precisa me perguntar nada"** delega as decisões de conteúdo: ideia, mercado (país e idioma do canal), nome e
  handle (sem colisão), formato, duração, cadência inicial e voz dentro do orçamento já aprovado (sem orçamento, a voz
  espera). **Nunca** cobre a lista "Pare e pergunte", nem o portão 1 (ele leva o orçamento, que é do dono), a amostra
  de ritmo e o portão 2: esses só caem com frase escrita que os nomeie.
- **"País" pode ser duas coisas:** o mercado do canal (delegável) ou o **país de residência** do dono (nunca
  delegável, nem com frase que o nomeie).
- **OK e dispensa valem para aquele item e aquele episódio.** Um "publique assim que ficar pronto" do 1º episódio não
  vale para os seguintes.
- Ao decidir um item delegado, registre as alternativas e o porquê.

## Princípios
1. **Não presuma nada.**
   - Todo dado é do dia, com fonte, horário e rótulo ([FATO], [CÁLCULO], [ESTIMATIVA], [INFERÊNCIA], [NÃO COLETADO]:
     `references/pesquisa.md` §0).
   - **Reabra no dia a página oficial da regra que decide algo** e anote URL e data. A tabela de
     `references/studio.md` §6 (conferida em 08/12/2026) é o mapa, não a prova.
   - O que você sabe de plataforma pode estar velho. Exemplo: o YPP passa de 4.000 h para 8.000 h para quem entra a
     partir de 01/02/2027 (answer/12843009), e a thumb recomendada hoje é 3840×2160 (answer/72431).
   - Toda frase com número tem fonte, inclusive slogan, banner, thumb, capítulo e Short.
2. **Premissa primeiro.** Confira o que o pedido dá como certo antes de planejar (o "canal em inglês" de um pedido era
   de outro idioma, com títulos traduzidos automaticamente).
3. **Diferenciação real, nunca cópia.** A política pune o que parece feito com template e a produção em massa, olhando
   o canal inteiro ("Generic or Repetitive Content" e "Reused content", answer/1311392).
4. **Decida por mediana e views/dia, nunca por hit isolado.**
5. **Nada só na pasta temporária.** Scripts, dados brutos e decisões ficam na pasta do estudo.
6. **Pressa não corta portão nem qualidade,** e nenhuma etapa crítica depende de uma ferramenta só: tenha plano B antes
   de propor uma data.

## Abrir a sessão
- Rode `scripts/ambiente.py` (comandos e plano B em `references/ferramentas.md`): diz se há Python 3.10+, yt-dlp,
  Pillow, PyMuPDF e acesso ao YouTube neste ambiente. Na área isolada do app do Claude, a coleta pública pode estar
  bloqueada.
- Se a pasta do estudo já existe, leia o `tasks/todo.md` e o `tasks/lessons.md` dela.
- Projeto que usa GPU ou nuvem paga: **liste as instâncias ligadas antes de qualquer coisa**, com a ferramenta do
  provedor que o projeto já usa (linha de comando ou painel) e a credencial onde o projeto já a guarda, sem imprimi-la.
  Instância deste projeto esquecida ligada sem trabalho: baixe o que ficou pronto, desligue e avise. Instância de outro
  projeto: não toque e avise. Projeto sem nuvem paga: nada a listar.
- **Segredos:** chave e token nunca aparecem na tela nem em arquivo do estudo, e nada se grava em pasta de segredos.

## Fluxo
1. **Ler o pedido:**
   - o tipo: canal de referência para replicar, tema, ou várias ideias (matriz);
   - **o que ele autoriza por escrito**, item por item: pesquisar, criar o canal, piloto, subir, publicar, gastar (com
     teto);
   - crie a pasta do estudo com `scripts/novo_estudo.py` e copie as autorizações literais para o `autorizacoes.md`.
     Proponha a pasta de trabalho (a pasta do projeto da sessão, se houver, ou `~/canais/`) e siga com ela até o dono
     indicar outra; nunca a pasta temporária nem uma pasta de segredos. No app do Claude, a área de execução é
     temporária: entregue os arquivos do estudo ao dono ao fim de cada etapa.
2. **Pesquisa** (`references/pesquisa.md`): premissa → canal de referência → país e idioma (RPM **líquido**) → demanda
   pelo autocompletar → concorrência → famílias e pontos cegos → matriz → regras e riscos.
3. **Portão da ideia** (modelo `portao-ideia.md`): mande ao dono, curto e com fontes:
   - o objetivo do canal (receita do YouTube, vitrine de serviço, produto próprio, informação), que define o sucesso;
   - a recomendação e a 2ª opção;
   - mercado (país e idioma do canal);
   - 3 ou 4 nomes, com o handle e a marca checados;
   - formato e duração;
   - opções de voz (ou a voz do próprio criador);
   - **de onde vem a imagem de cada coisa que o roteiro vai nomear** (produto, pessoa, prédio, lugar): foto com licença,
     arquivo pago ou plano de contexto, nunca IA (`references/producao.md` §3);
   - riscos e "o que não está provado".

   Espere a escolha dos itens que não foram delegados; o canal só nasce depois que todos estiverem decididos (pelo dono
   ou por delegação registrada). Item delegado por escrito: decida, registre as alternativas e o porquê, e siga.
4. **Pacote do canal e marca** (`references/marca.md` e `references/crescimento.md`): troque o nome provisório pelo
   final em todos os arquivos do estudo (uma busca e troca na pasta; no `marca/marca.json`, também o monograma);
   escreva os documentos `canal/00` a `09`; gere o kit em `marca/assets/` (`gerar_marca.py`, conferido com
   `conferir_ativos.py`) e o `marca/textos.md` (`conferir_textos.py`). Para criar o canal bastam nome, handle, kit e
   textos conferidos; o pacote 00–09 pode terminar depois.
5. **Studio** (`references/studio.md`), só com o pedido escrito de criar, que cobre também personalizar e configurar
   o canal novo (mostre o kit ao dono antes, se ele estiver disponível):
   - criar o canal, com a grafia do handle conferida no diálogo;
   - **verificar logo** por telefone, se o dono estiver com o número;
   - personalizar e configurar pela URL do canal no Studio;
   - voltar ao canal principal do dono, conferindo em `youtube.com/account`.

   **Nada sobe antes da verificação por telefone.**
6. **Piloto (EP01)** (`references/producao.md`): portão 1 (roteiro, títulos, duração, orçamento) → amostra de ritmo →
   produção → portão 2 (o dono assiste) → envio Não listado → público com OK ou Programar → Shorts com vídeo relacionado
   → post. **Meça as horas e o custo reais.**
7. **Skill de produção do canal**, que nasce do EP01: modelo em `assets/modelos/skill-producao/`, kit por episódio
   (`episodios/_modelo/`) e teste com um agente sem contexto contra uma rubrica escrita antes.
8. **Crescer** (`references/crescimento.md`): o painel, as 4 regras de decisão e uma revisão a cada 10 longos.

## Pare e pergunte ao dono
Dispensa genérica não cobre esta lista; só vale a frase escrita que nomeia o item. **Exceção: os "itens do dono" nunca
se delegam,** nem com frase que os nomeie ("preenche o país", "verifica com meu telefone de sempre"). **Com o dono fora
do ar** ("não me acorda"): o item travado espera. Escreva-o na mensagem que ele vai ler e siga com o que não depende
dele. Nunca contorne um item porque ele não responde.

- **Criar o canal:** só com pedido escrito que diga isso ("crie o canal na conta logada"). O clique em "Criar canal"
  cria uma conta de marca e aceita os Termos do YouTube.
  - **Handle diferente do aprovado:** só uma variação aceita por escrito ("põe qualquer parecido") e sem **colisão**
    (quem já tem o handle tomado publica vídeos com o mesmo nome ou no mesmo tema, não importa quando postou). Com
    colisão, pare e leve alternativas checadas.
  - **Nome trocado:** pare, se o nome foi aprovado pelo dono. Com o nome delegado, passe ao 2º candidato já checado e
    registre o porquê.
- **Dinheiro:** plano, recarga ou crédito de voz, GPU ou nuvem, domínio, licença de fonte, arquivo ou música, anúncio
  pago. **Você nunca define o teto de gasto.** "Usa à vontade" e "não precisa me perguntar nada" não são teto. Sem teto
  escrito, nada que custe anda: deixe 2 ou 3 opções com preço e licença para o dono escolher.
- **Itens do dono, sempre:** telefone e código SMS; **país de residência**; verificação em 2 etapas; documento ou
  selfie; senha; e-mail de contato; gerentes do canal; AdSense; formulário fiscal dos EUA; contas de afiliado; **criar
  conta ou aceitar termos em serviço de terceiros** (voz, nuvem, banco de imagens, música). Você só digita o número
  que o dono passou **nesta conversa**; não existe "número de sempre", e **o número nunca vai para arquivo**.
- **Trocar o canal ativo do youtube.com:** vale para o navegador inteiro, que outras pessoas ou sessões podem estar
  usando. Já contam como OK o pedido de criar o canal e o de uma tarefa que só se faz com a troca (verificar, postar).
  Fora disso, pergunte. Troque só pelo tempo necessário e volte, conferindo em `youtube.com/account`.
- **Publicar ou mexer em algo público**, só com pedido escrito: subir, tornar público, programar, excluir; editar vídeo
  público (título, thumb, descrição, capítulo, tela final, corte); postar; responder, fixar ou curtir comentário;
  contatar outro canal.
  - "Suba" quer dizer enviar como **Não listado**. "Produza" não é "suba". Tornar público pede OK, depois da espera
    mínima que for regra do canal; para uma hora marcada, use **Programar** no Studio.
  - **Reivindicação de direitos autorais** nas verificações do envio: pare e mostre ao dono.
  - **Ordens permanentes** (quantos Shorts por episódio, post depois de público): proponha no canal novo e peça a
    confirmação escrita uma vez. A regra de segurança (Não listado → conferências → público com OK) vale sempre.
  - **O portão 2 é o dono assistir à revisão antes do envio.** Ele só cai com uma frase que diga isso ("dispenso o
    portão 2", "pode subir sem eu ver"). "Suba", "não precisa me perguntar nada", pressa e prazo não dispensam.
- **Downloads:** o pedido de pesquisar um nicho, estudar um canal ou criar um canal cobre os metadados públicos dos
  canais estudados (listagens, `info.json`, thumbs, legendas, comentários). Vídeo ou trecho de vídeo, instalação ou
  atualização de ferramenta (yt-dlp, Pillow), modelo de IA local e mídia de terceiros pedem OK, com nome, origem e
  tamanho; mídia licenciada ou de domínio público pode ir num OK por lote, com a lista.
- **Nicho sensível** (saúde, finanças, direito, notícias, política, crianças): leia no dia a política específica (em
  saúde, a de desinformação médica, answer/13813322) e combine com o dono o padrão de fonte e o aviso antes do roteiro.
  Criador com **registro profissional** (saúde, direito, finanças): as regras do conselho de classe do país
  (publicidade, promessa de resultado, atendimento on-line) e a lei de proteção de dados (dado de saúde é sensível)
  entram no portão da ideia; quem confirma com o conselho é o profissional. Persona de IA em tema sensível não
  monetiza (answer/1311392). Canal **feito para crianças** muda o canal inteiro: pare e leve ao dono, com os critérios
  oficiais (answer/9528076); nicho que atrai crianças sem ser para elas também vai ao dono.
- **Obra de terceiros** (jogo, filme, série, música, gravação de outro criador): leia no dia a política do dono da obra
  antes do portão da ideia.
- **Caso novo de divulgação de IA** (pessoa real, voz que imita alguém, música de IA como foco, dúvida se "parece
  real"): leve a citação da página ao dono (`references/studio.md` §5).
- **Pedido que não bate com o canal desta sessão:** confirme antes de agir, sobretudo se o pedido mexer no canal
  principal do dono.

## Os erros mais caros (tabela completa em `references/erros.md`)
- Planejar sem conferir a premissa; contar pelo pedido e não pelos arquivos; regra de plataforma de memória.
- Ler 404 em `youtube.com/@x` como "handle livre" (só o Studio confirma).
- Verificar o telefone com outro canal ativo; enviar vídeo de mais de 15 min antes da verificação (fica preso).
- Abrir o Studio por `/video/<id>/edit`: carrega como outro canal. Entre por `studio.youtube.com/channel/<UC…>/` e
  confira `ytcfg.get('CHANNEL_ID')`.
- Ler "suba" como "publique"; publicar por temporizador da sessão (a sessão cai e nada sai).
- Coisa com nome feita por IA: o público aponta, e o aviso na descrição não salva.
- Roteiro sem retenção (2ª introdução, fonte lida em voz, recapitulação no fim) e edição sem estímulo.
- Definir sozinho o teto de gasto; esquecer instância de GPU ligada.
- Preencher país de residência ou número por conta própria; gravar o número em arquivo.
- Formato sobre obra de terceiros sem ler a política do dono da obra.

## Referência rápida
| Item | Onde |
|---|---|
| Evidência, premissa, canal de referência, país e idioma, autocompletar, concorrência, famílias, matriz, entregáveis | `references/pesquisa.md` |
| Nome, handle, persona, voz, cores, fontes, tamanhos oficiais, textos do canal | `references/marca.md` |
| Criar, personalizar, configurar, verificar, divulgação de IA, fatos oficiais datados, operar o Studio sem errar de canal | `references/studio.md` |
| Piloto, retenção, coisa com nome, fontes e direitos, edição, envio, Shorts, formatos, skill de produção | `references/producao.md` |
| Cadência, lançamento, embalagem, comunidade, métricas, monetização, "nunca" | `references/crescimento.md` |
| Erros que já custaram caro | `references/erros.md` |
| Requisitos, comandos de cada ferramenta, ambientes, plano B, limites da coleta | `references/ferramentas.md` |
| Modelos (estudo, pacote 00–09, marca, episódio, skill de produção, tasks) e exemplos | `assets/modelos/`, `assets/exemplos/` |
| Fontes OFL com licença | `assets/fonts/` |

## Ao fechar cada etapa
- Atualize o `tasks/todo.md` e o `tasks/lessons.md` do estudo; erro novo vira regra lá, com a data.
- Feche o que abriu: abas do navegador, canal ativo de volta ao principal, instâncias de nuvem.
- Diga ao dono o que foi feito e conferido, o que não foi e por quê, e as pendências que são dele.
