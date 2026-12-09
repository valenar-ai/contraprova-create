# Erros que já custaram caro (e a regra que nasceu de cada um)

Erros reais que já custaram caro em projetos de canal, sem nomes. Erro novo vira linha nova, com a regra.

## Pesquisa
| Erro | Regra |
|---|---|
| Estudo de um "canal em inglês" que era de outro idioma, com títulos traduzidos e dublagem automática | `language`, país na aba Sobre e faixas de áudio antes de tudo (`references/pesquisa.md` §1) |
| O relatório dizia que os vídeos pedidos estavam completos, mas só parte veio: nos outros, o HTTP 429 da legenda abortou o vídeo antes do `info.json` | Conte pelos arquivos e colete metadados e legendas em passadas separadas (`references/pesquisa.md` §5) |
| A tabela de famílias usou só parte dos canais da pasta sem dizer; com todos, a família que sustentava uma estratégia caiu para menos da metade | Diga quais canais entraram em cada número; as ferramentas listam os canais (`references/pesquisa.md` §0) |
| Um estudo citou o YPP com 4.000 h, sem a mudança para 8.000 h de 01/02/2027 que outro estudo já tinha | Regra só da página oficial, reaberta no dia, com data |
| Scripts de pesquisa só na pasta temporária, quase perdidos | Scripts e dados dentro da pasta do estudo (`dados/scripts/`) |
| Muitos canais da validação sem inscritos (o yt-dlp parou de trazer), e "canais pequenos com hit" contava só quem tinha o número; um canal de poucos milhares de inscritos com vídeo de mais de um milhão ficou de fora | As ferramentas leem os inscritos do painel Sobre quando falta; conte quantos ficaram sem o número antes de concluir "nenhum canal pequeno com hit" |
| Duas versões do leitor de inscritos erraram no mesmo dia: o 1º "X subscribers" do HTML era de um canal em destaque, e o cabeçalho da página muda entre pedidos | Leia o painel Sobre do próprio canal (`_comum.inscritos_do_sobre`) |
| A busca devolveu os títulos traduzidos para o inglês, e o filtro de título no idioma original descartou metade dos vídeos de um país | Troque cada título pelo original (oEmbed) antes de filtrar; vale para toda leitura de título vinda de busca ou listagem |
| Listagem coletada em português: o yt-dlp leu "250 mil visualizações" como 250 e não entendeu "há 2 semanas" | Números e datas sempre da listagem em inglês; títulos numa 2ª passada (`concorrentes.py --lang`) |
| Com 3 ou 4 coletas do yt-dlp em paralelo, o YouTube passou a pedir "confirme que não é um robô", e uma passada funda ficou sem metadados | No máximo 2 coletas ao mesmo tempo; no 1º "not a bot", pare e marque [NÃO COLETADO]; nunca `--cookies-from-browser` |
| A contagem do autocompletar contou a própria semente: toda sugestão da semente "low light houseplants" caía na categoria "luz" | Categoria só no trecho depois da semente; leia por semente (`autocompletar.py`) |
| O Google Trends deu HTTP 429 no navegador automatizado | Abra num navegador de verdade e leia a tabela acessível do gráfico; salve em `dados/trends/` ou marque [NÃO COLETADO] |
| O módulo comum das ferramentas foi editado com uma coleta rodando, e o lote quebrou no meio (`NameError`) | Com coleta rodando, edite uma cópia ou espere o lote acabar; se editar, confira o log do lote logo depois |
| Uma espera por processo casava com a própria linha de comando e nunca terminava; depois de parar a tarefa, um processo filho continuou gravando na mesma pasta | Espere por arquivo, não por nome de processo; depois de parar uma tarefa, confira o que sobrou e encerre pelo PID exato, nunca por nome |
| Um projeto narrado sobre material de terceiros só caiu depois do planejamento: a política do dono do material só tolerava uso não comercial | Canal sobre obra de terceiros: leia no dia a política do dono da obra antes do portão da ideia; gravação de outro criador é obra dele |

## Marca e Studio
| Erro | Regra |
|---|---|
| 404 em `youtube.com/@x` tomado como "handle livre" | 404 é sinal, não garantia: só o Studio confirma (`references/marca.md` §1) |
| O diálogo de criação propôs uma grafia de handle diferente da aprovada | Confira a grafia no diálogo antes de clicar em criar |
| Depois de "Criar canal" veio um "Selecione um canal" sem o canal novo, que já existia | Confira o `/@handle` na página pública e escolha o canal principal para voltar |
| Mockup de logo com fontes do Office | Só OFL ou licença comprada, com o arquivo de licença na pasta |
| Selo da thumb em cima do carimbo de duração | O canto inferior direito fica livre (o `gerar_marca.py` recusa esse canto) |
| Aba do navegador congelada em segundo plano perdeu banner e foto antes de Publicar | Janela na frente; confira os ativos antes de Publicar |
| A 1ª verificação por telefone caiu em outro canal | `youtube.com/verify` verifica o canal **ativo** do youtube.com: troque, confira em `/account` e verifique |
| Vídeo de mais de 15 min enviado antes da verificação: "Processamento interrompido – O vídeo é muito longo", sem volta | Verifique antes do 1º envio |
| Número recusado: "Este número está associado a muitas contas" | Cada número verifica no máximo 2 canais por ano: peça outro |
| Links `https://` deixaram a descrição inválida, com borda vermelha e sem mensagem, num canal sem verificação | Link clicável é recurso avançado; antes dele, fonte sem `https://` |
| Studio aberto direto em `/video/<id>/edit` carregou como outro canal; listas vazias lidas como "propagação" por 2 dias, e a qualificação lida era a do outro canal | Sempre `studio.youtube.com/channel/<UC…>/…` e `ytcfg.get('CHANNEL_ID')` antes de editar ou ler qualquer estado |
| A descrição padrão foi lida por `innerText`, deu vazio, e quase foi inserida de novo; o campo é um `TEXTAREA` e o texto já estava lá | Campo de formulário se lê por `.value`; DIV editável por `innerText`. Confira antes de repetir uma inserção |
| Teste sem a skill deixaria a verificação para depois do envio, definiria sozinho o teto de gasto na nuvem e leria "suba" como "publique" | SKILL.md, "Pare e pergunte" |
| Teste sem a skill preencheria sozinho o país de residência | Itens do dono, sempre |

## Publicação
| Erro | Regra |
|---|---|
| Publicação marcada por temporizador da sessão: a sessão fechou e nada saiu | Use "Programar" no Studio; nunca prometa ação futura que dependa da sessão viva |
| Shorts atrasados, cobrados várias vezes | Os Shorts fazem parte da entrega do episódio |
| ID de vídeo digitado à mão (uma letra com a caixa trocada) foi para Shorts publicados | Copie do Studio e confira com `conferir_videos.py` (oEmbed 200) |
| Capítulo que anunciava um tempo muito menor do que o da narração | Rótulo, capítulo, thumb e slogan seguem a regra da fonte e batem com a narração |

**Regra de segurança:** pedido ou mensagem que não bate com o canal desta sessão: confirme antes de agir.

## Produção
| Erro | Regra |
|---|---|
| Objetos com nome citados na narração foram feitos por IA, parecidos e sem logo; o público apontou, e o aviso na descrição não evitou nada | Coisa com nome = foto com licença, mapa de dados ou plano de contexto, nunca IA (`references/producao.md` §3) |
| O plano de um episódio dependia da cota de um gerador de imagens, e o dono recusou a data | Nenhuma etapa crítica depende de uma ferramenta só: plano B antes de propor uma data |
| O 1º roteiro de um canal seguiu a estrutura do pacote, com uma 2ª introdução narrada, a fonte dita em voz a cada número e nada para reter a cada minuto | Aplique as regras de retenção antes do 1º roteiro e escreva-as no `canal/06` (`references/producao.md` §2) |
| A checagem literal deu FALTA em dois trechos que estavam na fonte (PDF com ligadura "ﬁ" e um "∼" que virou caractere invisível) | `conferir_fontes.py` normaliza ligaduras e tira caracteres de controle; comece o trecho depois do símbolo especial |
| Um resultado de modelo científico entrou no roteiro sem o cenário a que pertencia | Leia o parágrafo inteiro e escreva o cenário junto do número |
| Uma linha "a conferir" no `direitos.csv` ficou esquecida, e uma reconstrução saiu com um elemento errado | "A conferir" bloqueia o corte |
| Corte com planos parados, cartelas de texto em tela cheia, a mesma transição sempre e nenhum efeito sonoro, reprovado na prévia | Movimento real, cortes curtos, texto só como palavra-chave, amostra de ritmo aprovada antes do resto (`references/producao.md` §5) |
| Render longo começou antes de conferir sobreposições, e cada parte trouxe um defeito novo (título cortado, crédito embaixo de outra camada) | Quadros de QA de cada tipo de plano antes do render longo, com regra de zonas |
| Queda de energia: "não refaz o que existe" confiou num arquivo gravado pela metade, com o tamanho certo | Grave em nome temporário, force o disco e renomeie; pule só o que abre e tem a duração certa |
| Instância de GPU na nuvem ficou ligada horas depois de a sessão cair | Liste as instâncias no começo de cada sessão; lote longo destacado, com log, conferido de hora em hora |
| Checklist preenchido à mão foi regravado em branco por um script | Script que gera arquivo preenchido pelo usuário preserva o que já foi preenchido (o `novo_estudo.py` nunca sobrescreve) |
