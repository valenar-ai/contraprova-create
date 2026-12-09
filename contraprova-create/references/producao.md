# Produção: o piloto (EP01) e a skill de produção do canal

O pacote não traz kit de produção: o piloto define o pipeline do canal, e dele nasce a skill de produção. O que segue
vale para qualquer formato; o §7 separa o que muda entre canal sem rosto e quem aparece em vídeo.

## 1. Portões do episódio
- **Portão 1, antes de produzir:** roteiro, 2 ou 3 opções de título, a thumb planejada, a duração prevista, o
  **orçamento** (voz, nuvem, música, arquivo: o teto é do dono) e a fonte de imagem de cada coisa com nome (§3).
- **Amostra de ritmo:** 30 a 60 s editados para o dono aprovar o ritmo antes de produzir o resto (§5).
- **Portão 2, antes do envio:** o dono assiste à revisão (uma versão em 720p basta). Ele só cai com uma frase escrita
  que diga isso ("dispenso o portão 2", "pode subir sem eu ver"). "Suba", "não precisa me perguntar nada", pressa ou
  prazo ("público hoje") **não** dispensam: mande a revisão e pergunte.
- OK e dispensa valem **para aquele episódio**. "Não precisa me perguntar nada" não dispensa nenhum dos três (portão 1,
  amostra de ritmo, portão 2): o portão 1 leva o orçamento, que é do dono, e os outros dois só caem com frase escrita
  que os nomeie.
- **Pressa não corta portão nem qualidade.** Proponha uma data. Num caso real, com render na nuvem, o primeiro episódio
  de um canal ficou público cerca de um dia depois do pedido de criar o canal.
- **Plano B antes de propor uma data:** nenhuma etapa crítica depende de uma ferramenta só. Num caso real, um plano
  dependia da cota de um gerador de imagens, e o dono recusou a data por isso.

## 2. Roteiro com retenção (observado em canais narrados reais)
- **Título e thumb fechados antes do roteiro.** O cold open paga a promessa da thumb em 5 a 10 s. Nada de "bem-vindos"
  nem de "antes de começar"; vinheta só depois de uns 30 s.
- **Cold open de até ~110 palavras**, terminando numa promessa contável ("quatro erros: …").
- **Ato 1 antes de 0:50, sem segunda introdução narrada.** Numa curva de retenção real, a segunda introdução foi a maior
  porta de saída.
- **A cada 60 a 90 s, um destes:** pergunta direta ao espectador; número surpreendente repetido com humor seco; mito
  corrigido; cena concreta ou evento físico. Marque no roteiro (↺ ? ≈ ! ▶).
- **Ganchos abertos:** prometa o que vem e pague depois ("guarde esse número: ele volta no fim").
- **Fonte não se lê em voz alta:** a fonte vai para a tela, em letra pequena. Na fala, só o grau de certeza ("isso é
  sólido", "os modelos concordam") e, quando a autoridade é o ponto, o nome da instituição. Num canal real, cada
  "segundo fulano…" custou vários pontos da curva.
- **Fecho curto, até ~100 palavras, sem recontar:** a recapitulação do fim foi onde uma curva real mais caiu.
- **Conte as palavras antes do portão.** Num canal narrado real, o ritmo ficou na ordem de 150 palavras por minuto: 20
  min dão cerca de 3 mil palavras. Meça o ritmo do seu narrador.
- **Regras de fato:** todo número tem fonte, inclusive em capítulo, thumb, título, Short e cartela; grau de certeza dito
  em voz; resultado de modelo científico se lê no parágrafo inteiro e se escreve com o cenário junto do número; nada de
  desastre real recente reconstruído nem vítima simulada; nada de previsão de saúde, finanças ou política como
  conselho; erro apontado nos comentários vira correção fixada.
- **Saúde, finanças e direito:** educação geral, nunca orientação individual (nem no vídeo, nem em resposta a
  comentário); quem traça a linha é o profissional responsável. O aviso fixo vai no rodapé da descrição; na fala ou na
  tela, só onde o tema pede (remédio, risco, dinheiro), nunca como introdução fixa, que derruba a retenção.
- **Roteiro com IA** (permitido, com processo): as fontes são reunidas por nós (5 a 15 por episódio); o rascunho sai
  delas; cada frase com número é conferida na fonte antes do portão 1; revisão humana de tom e de fatos; o roteiro final
  marca a fonte de cada número ([F03]). Nada de roteiro gerado em lote: cada episódio tem pauta própria (a política
  pune produção em massa).

## 3. Imagem: a coisa com nome
- **Coisa com nome** na narração, cartela, capítulo, Short ou thumb (produto, modelo, marca, pessoa, prédio, lugar) =
  **foto real com licença, mapa de dados ou plano de contexto. Nunca IA "pela forma".** Num canal real, objetos com
  nome citados na narração foram feitos por IA, parecidos e sem logo; o público apontou cada um e chamou o vídeo de
  genérico, e o aviso na descrição não evitou nada.
- Decida a fonte de imagem de cada coisa com nome no portão da ideia e no portão 1. Se o nicho é a própria coisa e não
  há foto livre, isso é risco do formato: diga no portão.
- A IA ilustra cenas, não a coisa que o público conhece.
- **Coisa que só existe em ilustração** (exoplaneta, buraco negro, espécie extinta, fenômeno sem foto): use a
  ilustração ou simulação oficial de uma agência ou instituição, com licença e crédito, rotulada como ilustração na
  tela. IA "pela forma" continua fora.
- **Antes do corte, leia as palavras ditas durante cada plano de IA:** nome próprio de lugar na fala pede foto real, mapa
  de dados ou plano de contexto (exceção só se o portão 1 aprovou por escrito).
- **Reconstrução com data** mostra o que marca aquela data, com dado licenciado.
- Nada de pessoa real identificável feita por IA, logo inventado ou anacronismo.

## 4. Fontes e direitos
- **Checagem literal:** `episodios/epNN-slug/checagem.tsv` (id, url, trecho) e
  `python -I scripts/conferir_fontes.py episodios/epNN-slug` antes do portão 1. A ferramenta normaliza ligaduras e
  símbolos de PDF; se der FALTA num trecho que está na fonte, comece o trecho depois do símbolo especial (∼, ≈,
  sobrescritos).
- **`direitos.csv` por episódio:** item, tipo, fonte ou URL, licença, autor ou crédito, uso no vídeo, status. Linha "a
  conferir" **bloqueia o corte** (num caso real, uma linha "a conferir" esquecida deixou um mapa errado ir para o
  render).
- Só material licenciado ou de domínio público; trilha de biblioteca licenciada; nunca música pop.
- Obra de terceiros: a política do dono da obra, lida no dia (`references/pesquisa.md` §1).

## 5. Edição com estímulo
Num caso real, um corte saiu com planos parados e longos, dezenas de cartelas de texto em tela cheia, pouco movimento
real, a mesma transição em todo corte e nenhum efeito sonoro, e foi reprovado na prévia: cansativo, texto demais, pouco
estímulo. O roteiro tinha retenção; a edição não. Regras desde então:
- A maioria dos planos com movimento real; cortes de 1,5 a 3 s no cold open e de 3 a 4 s no resto.
- Texto só como número ou palavra-chave animada sobre imagem.
- Transições variadas, com efeito sonoro.
- **Amostra de 30 a 60 s do ritmo** para o dono aprovar antes de gerar o visual e renderizar o resto.
- **Zonas:** imagem própria deixa livres os 22% de baixo (legenda), o canto inferior direito (fonte e crédito) e o
  superior direito (selo); título a pelo menos 5% da borda; câmera suave (até 3%) em imagem própria; legenda que repete
  o título sai.
- **Quadros de QA antes do render longo:** um quadro de cada tipo de plano (gráfico, mapa, foto com crédito, clipe de
  IA, diagrama, cartela), conferindo as zonas. Num caso real, pular isso custou renders refeitos.
- Render longo em partes, com nova tentativa por parte, e a contagem de quadros conferida.
- **Arquivo longo é gravado em nome temporário**, forçado para o disco e só então renomeado; arquivo existente só é
  pulado se abrir e a duração conferir (ffprobe). Depois de uma queda de energia, confira com ffprobe tudo o que foi
  gravado nos últimos minutos.

## 6. Envio, público e Shorts
- **"Suba" quer dizer enviar como Não listado** (ou Privado). Tornar público pede OK. Para uma hora marcada, use
  **Programar** no Studio: nunca prometa ação futura que dependa da sessão viva (numa sessão real, a publicação por
  temporizador não aconteceu porque a sessão fechou).
- **Antes de público:** processamento em HD concluído; verificações de direitos limpas (**reivindicação de direitos
  autorais: pare e mostre ao dono**); divulgação de IA pela decisão do canal (`references/studio.md` §5); capítulos e
  links conforme o nível de recursos.
- **Espera mínima** entre o envio e o público: regra do canal proposta ao dono, no mínimo o tempo de processamento e
  das verificações.
- **Metadados:** `episodios/epNN-slug/metadados.md` e `python -I scripts/conferir_textos.py --arquivo …` (título,
  descrição, tags, capítulos, hashtags).
- **Shorts:**
  - Quantos por episódio é ordem permanente do dono, confirmada por escrito para este canal.
  - Cada um se sustenta sozinho e aponta para o episódio exato pelo **vídeo relacionado** (recurso avançado; o vídeo
    tem de ser público ou não listado, do seu canal).
  - Convite falado e mostrado nos últimos 5 s ("o episódio completo está no vídeo relacionado"); o episódio entrega a promessa do Short nos
    primeiros 5 a 10 s.
  - Ordem: o Short sobe Não listado quando fica pronto → o vídeo relacionado aponta para o episódio → o Short fica
    público (ou programado) só depois que o episódio estiver público, para quem clicar encontrar o episódio aberto.
  - Nenhuma URL é clicável na descrição nem nos comentários de um Short.
  - Shorts trazem gente, não horas: meça o Short pelos cliques no vídeo relacionado e pelos inscritos.
  - Os Shorts fazem parte da entrega do episódio: não ficam para depois.
- **Post na aba Posts** depois que o episódio fica público, se o dono confirmar (caminho em `references/studio.md` §7).
- **Cada episódio promete o seguinte** na tela final; quando o seguinte fica público, atualize a tela final do anterior.
- **Registro:** `episodios/epNN-slug/publicacao.md` com IDs copiados do Studio e conferidos (`conferir_videos.py`),
  horários e o que foi feito.

## 7. Módulos de formato
### Canal sem rosto (testado em canais reais)
- **Voz sintética** com licença comercial e orçamento de caracteres (`calcular.py narracao`, com um roteiro real).
  Serviços que usam o texto vizinho como contexto: mudar a cena N invalida o áudio de N−1, N e N+1. Refaça esses três e
  confira de ouvido.
- **Imagem de IA** só para cena ilustrativa (§3). Movimento por profundidade (parallax) entorta pessoas e objetos: câmera
  rígida por padrão, profundidade só em plano conferido.
- **Divulgação de IA** pela decisão do canal (`references/studio.md` §5).
- **Render ou geração na nuvem (GPU):** liste as instâncias ligadas no começo de cada sessão; lote longo roda destacado
  da sessão, com log, e é conferido de hora em hora; instância deste projeto esquecida ligada é apagada (depois de baixar o que
  ficou pronto) e avisada; instância de outro projeto nunca se toca; o teto de gasto é do dono.
### Quem aparece em vídeo e usa a própria voz [não testado em canal real]
- **O que vale igual:** portões, estrutura de retenção, regras de fato, coisa com nome, fontes e direitos, zonas, envio
  e Shorts.
- **O que muda:** não há orçamento de caracteres de voz; o gargalo é o tempo de quem grava e edita. Meça as horas de
  gravação e edição no piloto (`calcular.py capacidade`) e grave em lote quando der; a fila de 3 episódios cobre
  doença e viagem. A persona é a própria pessoa (`references/marca.md` §2). Rosto e voz próprios sem alteração não
  pedem divulgação de IA; edição que faça a pessoa parecer dizer ou fazer o que não fez, pede.
- **Roteiro falado:** cold open e fecho escritos palavra por palavra; os atos em tópicos para a pessoa falar, com as
  marcas de retenção. O ritmo de palavras por minuto é medido na voz dela, não copiado do narrador.
- **Amostra de ritmo** vira um teste gravado (1 a 2 min no cenário real), editado em 30 a 60 s e aprovado antes da
  gravação completa: confere luz, som, entrega e enquadramento (com folga para o corte vertical dos Shorts).
- **Privacidade:** nada que mostre endereço, rua ou rotina. Outra pessoa (parente, paciente, convidado) só com
  autorização escrita de uso de imagem e voz, guardada na pasta do episódio e anotada no `direitos.csv`.
- **Fora do método testado:** câmera, luz e captação de som. Se o criador pedir, oriente com o manual do fabricante ou
  fontes técnicas citadas, com o rótulo "fora do método testado"; compra só com teto do dono.

## 8. Medir e nascer a skill de produção
- **Meça no piloto:** horas por etapa, caracteres ou créditos, custo de nuvem e retrabalho. Registre no
  `canal/09-producao-pipeline.md` e no `tasks/lessons.md`, e só então proponha a cadência (`calcular.py capacidade`).
- **Skill de produção:** o `novo_estudo.py` copia o modelo para `producao/skill-producao.modelo.md`. Crie a pasta
  `<slug>-videos/`, salve o modelo nela como `SKILL.md` e preencha o cabeçalho (`name` igual ao nome da pasta;
  `description` de até 200 caracteres, sem `<` nem `>`), as etapas, os portões, as regras de retenção, a tabela de erros
  (cresce a cada episódio) e as horas medidas. Instale onde o dono usa as skills (LEIA-ME desta skill, "Instalação").
- **Kit por episódio:** copie `episodios/_modelo/` para `episodios/epNN-slug/` a cada episódio, em vez de recriar à mão.
- **Teste a skill de produção** com um agente sem contexto, contra uma rubrica escrita antes do teste: sem a skill, com
  ela, corrija, reteste. Em casos reais, a skill de produção saiu do piloto em poucos dias.
