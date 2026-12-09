# Marca: nome, persona, voz, sistema visual e textos

## 1. Nome e handle
**O que pesou nos nomes que deram certo em casos reais:**
- **Ponte com o público:** uma cena ou palavra que os líderes do nicho já usavam nos hooks de maior sucesso, ou uma
  palavra que diz o diferencial do formato.
- **Cobre o escopo inteiro** sem prender o canal a um tema só.
- **Rende marca sonora e segmento fixo** (um som de abertura, um quadro recorrente com nome).
- **Não se parece com nenhum concorrente.**
- **Nome genérico tem SEO fraco:** contorne com um subtítulo fixo nas descrições (ex.: "Plantas de interior para
  iniciantes").

**Entregue 3 ou 4 alternativas**, com prós, contras e a lista dos nomes já ocupados.

**Checagem de handle:** `python -I scripts/checar_handle.py nome1 nome2 …`. No PowerShell, escreva sem `@` ou entre
aspas simples: `@nome` sem aspas some sem aviso. Para cada handle, a ferramenta faz a regra básica, o HTTP da página
pública (sem seguir redirecionamento) e, se ocupado, mostra o dono, se ele tem vídeo público e o título mais recente,
que é o que você precisa para julgar colisão.

| Código | Leitura |
|---|---|
| **404** | Não havia canal com esse handle naquele momento |
| **200** | Ocupado: veja o dono na tabela |
| **3xx** (página de consentimento), **429** ou sem resposta | Inconclusivo |

**404 não garante nada.** Não existe verificador oficial; só o Studio confirma, no momento de reservar. Regras oficiais
(answer/11585688, lida em 08/12/2026):
- de 3 a 30 caracteres, com letras e números de um dos 75 idiomas aceitos;
- `_ - . ·` são permitidos, mas não no começo nem no fim;
- não pode parecer URL nem telefone;
- não diferencia maiúsculas de minúsculas;
- dá para trocar até 2 vezes em 14 dias, e o handle anterior fica reservado por 14 dias;
- o YouTube pode alterar, retomar ou remover um handle.

**Marca registrada e domínio:** consulte o órgão do país-alvo (USPTO, UKIPO, CIPO, IP Australia, EUIPO, INPI…) e o
domínio `.com`, só consultando, nunca comprando. Anote o resultado no portão da ideia, ou escreva NÃO VERIFICADO. Isso é
**aviso, não parada.** Pare só se aparecer conflito: marca registrada igual ou parecida no mesmo ramo, ou um canal
ativo com o mesmo nome.

**Quem decide:** o nome é do dono.
- O agente escolhe sozinho só com dispensa escrita: "escolha o nome", "não precisa me perguntar nada" ou o nome já dado
  no pedido. Nesse caso, registre as alternativas e o porquê.
- **Handle tomado na hora da criação:** use uma variação só se o pedido aceitou isso por escrito ("põe qualquer
  parecido") e não houver **colisão**: quem já tem o handle tomado publica vídeos com o mesmo nome ou no mesmo nicho
  (o mesmo tema do canal novo, não a categoria larga do YouTube), não importa quando postou. Com colisão, pare e leve
  alternativas checadas. Prefira variação sem números (ex.: com "The" ou "Channel" no começo ou no fim).
- **Nome delegado por escrito:** se o handle do nome escolhido colidir, passe ao 2º candidato já checado e registre o
  porquê. "Nome trocado: pare" vale para o nome que o dono aprovou.

## 2. Posicionamento, persona e voz
- **Posicionamento:** uma frase (o que o canal é, para quem, com qual prova). Junto, uma tabela "Vamos ser / Não vamos
  ser".
- **Tom:** mostre o lado bom e o duro. O público de nicho corrige erro e exagero nos comentários.
- **Frases fixas:** tagline, abertura, convite para comentar e fechamento.
- **Marca sonora:** curta e reconhecível (por exemplo, duas notas no início e na tela final). Trilha só de biblioteca
  licenciada.

**Canal sem rosto, narrador sintético (testado em canais reais)**
- O narrador fala em "nós" e **nunca inventa biografia**: nada de memória ou biografia inventada. Memória em 1ª
  pessoa só citando espectadores reais, com licença pedida a cada um.
- Uma voz sintética fingindo memória própria engana o público e esbarra na política de conteúdo sem autenticidade.

**Quem aparece em vídeo e usa a própria voz [não testado em canal real]**
- A persona é a própria pessoa: a biografia é real e não se exagera. Valem as mesmas regras de fonte para qualquer
  número ou afirmação.
- Rosto e voz próprios, sem alteração, não pedem divulgação de IA. Clonar a própria voz para narração ou dublagem
  também está entre os casos isentos (answer/14328491, lida em 08/12/2026).

**Voz:** a voz é a marca. Escolha uma e troque no máximo uma vez, de preferência antes do 15º vídeo
(recomendação desta skill).

| Opção | A favor | Contra |
|---|---|---|
| A própria voz do criador | Autêntica, de graça, ninguém tira | Exige gravação, ambiente e constância |
| Voz desenhada no serviço de voz (só sua) | Não some, não imita ninguém, rápida | Precisa de ouvido para soar natural |
| Voz pronta de biblioteca | Rápida | O dono da voz pode retirá-la, e outros canais podem usar a mesma |
| Locutor contratado + clone, com contrato escrito que autoriza o clone e o uso no canal | Exclusiva; um humano por trás | Custo e contrato |
| Locutor gravando cada episódio | A mais autêntica entre as contratadas | Cara e lenta |

**Regras da voz:**
- **Plano com uso comercial**, e só recursos que a licença comercial cobre. Alguns serviços de voz não permitem uso
  comercial no plano gratuito nem em recursos Beta: confira os termos no dia.
- Nunca clone voz sem autorização escrita do dono da voz e nunca imite gente famosa.
- Alguns modelos de voz ignoram o parâmetro de velocidade: desacelere na pós-produção (ex.: rubberband) e confira de
  ouvido.
- **Orçamento de caracteres por mês:** `python -I scripts/calcular.py narracao --roteiro <roteiro real> --eps-mes N --cota C`.
  Se a cota não cobre a cadência, isso é dinheiro: pergunte ao dono.

## 3. Sistema visual
**Cor:**
- Monte a folha com as thumbs dos concorrentes (`folha_contato.py --modo concorrentes`) e escolha uma cor que
  **ninguém do feed usa**. Um canal real escolheu uma cor fora da paleta que os líderes repetiam.
- Uma cor de função vale mais que uma cor bonita: a mesma cor, sempre, para a mesma coisa (por exemplo, o elemento que o
  vídeo explica).
- Contraste: o `gerar_marca.py` mede texto × fundo e destaque × fundo (abaixo de 4,5:1, aviso).

**Fontes:**
- Só **OFL** (ou licença comprada), copiadas para `marca/fonts/` **com o arquivo de licença** ao lado. O pacote traz a
  Montserrat (OFL) em `assets/fonts/`, que o `novo_estudo.py` copia.
- Fonte que veio com o sistema ou com o Office é licenciada para uso no computador, não para logo de marca. Num caso real,
  um mockup saiu com fontes do Office e teve de ser refeito com fontes OFL.

**Ativos.** Limites oficiais lidos em 08/12/2026 (answer/10456525 e answer/72431); confira com
`python -I scripts/conferir_ativos.py --pasta marca/assets`:

| Ativo | Saída do gerador | Limite oficial |
|---|---|---|
| Foto do perfil | PNG 800×800 (escolha nossa, não regra) | JPG, GIF, BMP ou PNG, sem GIF animado; até 15 MB; aparece a **98×98**: teste a 98 e a 48 px |
| Banner | PNG 2560×1440, mais uma versão com a guia da área segura | Mínimo 2048×1152 (16:9); área segura de 1235×338 no tamanho mínimo (no 2560×1440, cerca de 1542×422 centrada: o `conferir_ativos` calcula para o tamanho real); 2560×1440 recomendado (TV); até 6 MB |
| Marca d'água | PNG 150×150 transparente | Mínimo 150×150, quadrada, menos de 1 MB; a opção "fim do vídeo" mostra nos últimos 15 s; não aparece em vídeo feito para crianças |
| Thumb | JPG 3840×2160 (qualidade ~90) | Recomendado **3840×2160** para vídeo e **2160×3840** para Short; largura mínima de 640 (vídeo) e altura mínima de 640 (Short); JPG ou PNG; até 50 MB no computador; exige conta verificada |
| Tela final | Modelo 1920×1080 com as zonas, se o canal usar | Elementos do Studio por cima |
| Brand board | PNG 1920×1080 | — |

Ferramentas de navegador de agentes podem recusar arquivo acima de 10 MB (observado em uso real): mantenha as thumbs
abaixo disso.

**Thumb:**
- **3 a 5 templates** por família de tema, com um **selo fixo da série** num canto. O selo **nunca** vai no canto
  inferior direito, onde fica o carimbo de duração (um gerador antigo errou isso; o `gerar_marca.py` recusa).
- **Texto:** poucas palavras, que **acrescentam** ao título sem repeti-lo. No estudo da vidIQ com 500 thumbs de vídeos
  que superaram a média do próprio canal, em 30 nichos, as que tinham texto usavam mediana de 5 palavras
  (vidiq.com/research/youtube-thumbnail-study, conferido em 08/12/2026). Em canais reais, de 1 a 4 palavras; num
  deles, no máximo 3.
- **Teste de legibilidade:** reduza as thumbs a **246×138** (`folha_contato.py --modo legibilidade`) e olhe a folha em
  100%. Se o público vê na TV, confira numa TV.
- **Anti-"IA genérica":** nada de pessoa real feita por IA, logo inventado ou anacronismo. Confira cada cena ilustrativa contra
  erros; o público aponta erro de IA nos comentários. Coisa com nome segue `references/producao.md` §3.

**Marca pessoal** (o criador aparece): a foto do perfil é o retrato da pessoa (800×800, rosto centralizado dentro do
círculo), conferido com `conferir_ativos.py --avatar` e `folha_contato.py --modo avatar`; o rosto também entra nas
thumbs (uma sessão de fotos com expressões e com o tema ajuda). O `gerar_marca.py` faz o banner, os templates e o
board; o monograma dele fica como plano B de avatar.

**Gerador:** `python -I scripts/gerar_marca.py --config marca/marca.json --saida marca/assets` gera avatar, banner (com
e sem guia), marca d'água, templates de thumb e brand board a partir do `marca.json` (modelo em
`assets/exemplos/marca.json`), e roda o `conferir_ativos` no fim. Os templates de thumb trazem um painel "[ IMAGEM
PRINCIPAL ]" que o criador troca pela imagem de cada episódio.

## 4. Textos do canal (`marca/textos.md`)
- **Cabeçalho:** nome, handle, ID e URL do canal (depois de criar), a conta (conta de marca na conta Google do dono), o
  slogan e o idioma com a variante: en-GB **ou** en-US, pt-BR **ou** pt-PT, nunca misturados.
- **Descrição do canal**, até 1.000 caracteres (documentação da API do YouTube; o Studio mostra o contador):
  1. o slogan;
  2. o que é, em 2 frases;
  3. 3 ou 4 tópicos do diferencial;
  4. a linha de transparência, **"Como fazemos"**: quem pesquisa e confere, se a narração usa voz de IA e o que é feito
     com IA, e que os erros são corrigidos em público.
  - A promessa de cadência ("um episódio por semana") só entra se a fila sustentar.
- **Palavras-chave do canal:** uma linha separada por vírgula, com os termos que o público digita (os do
  autocompletar), até 500 caracteres.
- **Padrões de upload:** categoria, idioma do vídeo, título e descrição, visibilidade **Privado**, comentários com
  moderação **Básica**, umas 4 tags padrão e a **descrição padrão** (rodapé fixo).
  - O rodapé leva: assinatura e slogan, aviso de segurança se o nicho pede, "Como fazemos", convite para comentar,
    fontes e **no máximo 3 hashtags**.
  - O topo, os capítulos e as fontes entram por vídeo.
- **Palavras bloqueadas** (lista de partida; adapte ao idioma): crypto, bitcoin, forex, whatsapp me, telegram,
  contact me on.
- **Número no texto só com fonte:** vale para slogan, descrição, banner e thumb.
- **Conferência:** `python -I scripts/conferir_textos.py --descricao-canal descricao.txt --palavras-chave "…"`.
