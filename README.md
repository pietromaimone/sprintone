# CMA – Centro Inteligente de Monitoramento de Ativos Rodoviários

**Challenge FIAP 2026.2 – Motiva | Sprint 1**

## Equipe

| Nome | RM |
|---|---|
| Pietro Maimone | RM[preencher] |

---

## Sumário

1. [O problema](#1-o-problema)
2. [Frente 1 – Contexto e problema](#2-frente-1--contexto-e-problema)
3. [Frente 2 – Dados e nota de saúde](#3-frente-2--dados-e-nota-de-saúde)
4. [Frente 3 – Decisão, arquitetura e painel](#4-frente-3--decisão-arquitetura-e-painel)
5. [O papel da análise computacional e da IA](#5-o-papel-da-análise-computacional-e-da-ia)
6. [Plano para a Sprint 2](#6-plano-para-a-sprint-2)
7. [Fontes](#7-fontes)

**Opções de aprofundamento escolhidas**

| Frente | Opção escolhida |
|---|---|
| Frente 1 | **A** – Análise de equipamentos rodoviários |
| Frente 2 | **A** – Estruturação dos dados e **C** – Modelagem do índice de saúde |
| Frente 3 | **A** – Regras de diagnóstico e priorização e **C** – Arquitetura da solução |

---

## 1. O problema

A Motiva é uma empresa de infraestrutura de mobilidade que opera rodovias no Brasil. Ao longo dessas rodovias existem equipamentos como câmeras, painéis de mensagens, sensores de tráfego, estações meteorológicas e telefones de emergência, que ajudam a manter a segurança dos motoristas.

**O problema:** esses equipamentos falham, e as informações sobre eles ficam espalhadas em vários sistemas e planilhas. Por isso, é difícil saber quais estão piorando e qual deve ser consertado primeiro.

Além disso, contar alarmes não basta para saber se um equipamento está mal, por dois motivos:
- **Os alarmes não têm o mesmo peso.** Uma oscilação rápida de rede não é igual a um equipamento desligado.
- **Muitas falhas chegam aos poucos, sem alarme.** O equipamento vai piorando devagar até parar, como a bateria de um celular.

**A solução proposta:** um sistema (o CMA) que junta os dados de todos os equipamentos, dá uma **nota de saúde** para cada um, considera **o quanto ele é importante no lugar onde está** e recomenda **o que fazer e em quanto tempo**, sempre explicando o motivo.

> Todos os equipamentos e números usados como exemplo neste trabalho são **simulados**, em uma rodovia fictícia chamada SP-999.

---

## 2. Frente 1 – Contexto e problema

### 2.1 Principais equipamentos da rodovia

| Equipamento | Para que serve |
|---|---|
| **Câmeras (CFTV)** | Monitorar a pista em tempo real, 24 horas por dia |
| **Painel de Mensagens Variáveis (PMV)** | Avisar o motorista sobre acidentes, obras, neblina e rotas alternativas |
| **Sensor Automático de Tráfego (SAT)** | Contar e classificar os veículos que passam |
| **Estação meteorológica** | Medir chuva, visibilidade e outras condições do tempo |
| **Telefone de emergência (Callbox)** | Permitir que o motorista peça socorro ao centro de controle |

Todos eles enviam informações para o **Centro de Controle Operacional (CCO)** da concessionária, que acompanha a rodovia e aciona o atendimento.

### 2.2 Opção A – Análise de três equipamentos

Escolhi aprofundar **câmera, estação meteorológica e telefone de emergência** porque eles representam **três funções diferentes** da operação: **ver** o que acontece, **medir** o tempo e **pedir socorro**.

#### Câmeras (CFTV)

| | |
|---|---|
| **Função** | Monitorar a rodovia 24 horas por dia, com controle de posição e zoom. As mais modernas usam inteligência artificial para detectar sozinhas veículos parados, acidentes e congestionamentos. No Sistema Anchieta-Imigrantes, por exemplo, a detecção automática das câmeras abriu 73 chamados em 2022. |
| **Falhas possíveis** | Imagem escura ou fora de foco, perda de conexão, interferência na imagem, problema de gravação, câmera que não liga, alarme falso |
| **Dados para monitorar** | Se está respondendo ou não, quanto tempo ficou fora do ar, perda de sinal, nitidez da imagem |
| **Se parar** | O centro de controle fica sem ver aquele trecho e demora mais para confirmar acidentes e mandar socorro |

#### Estação meteorológica

| | |
|---|---|
| **Função** | Medir chuva, visibilidade e outras condições do tempo. As rodovias concedidas de São Paulo têm 32 estações. Na Rodovia dos Tamoios, quando a chuva passa de 100 mm, o centro de controle pode fechar a serra. Com neblina e visibilidade abaixo de 100 metros, é acionada a Operação Comboio. Os dados também são usados nas mensagens dos painéis (PMVs). |
| **Falhas possíveis** | Sensor sujo ou descalibrado, que dá leitura errada, e falha na transmissão dos dados |
| **Dados para monitorar** | Se cada sensor está enviando dados e se as leituras fazem sentido em comparação com estações vizinhas |
| **Se parar** | Decisões como fechar a serra ou acionar o comboio passam a ser tomadas sem medição confiável |

#### Telefone de emergência (Callbox)

| | |
|---|---|
| **Função** | Ligar o motorista diretamente ao centro de controle. Normalmente fica instalado a cada quilômetro da rodovia. Hoje, parte dos pedidos de socorro já chega por 0800 e WhatsApp, mas o telefone continua essencial onde não há sinal de celular. |
| **Falhas possíveis** | Bateria fraca, painel solar sujo, linha sem funcionar, vandalismo |
| **Dados para monitorar** | Carga da bateria e teste automático de chamada |
| **Se parar** | Quem está sem sinal de celular fica sem ter como pedir socorro |

**Conclusão:** a importância de um equipamento **depende de onde ele está**. Um telefone de emergência na cidade, com sinal de celular, faz pouca falta. O mesmo telefone na serra, sem sinal, pode ser a única forma de alguém pedir ajuda. Essa ideia virou a **criticidade** do sistema (seção 3.2).

### 2.3 Tipos de manutenção

Os conceitos seguem a norma brasileira **NBR 5462** (ABNT).

| Tipo | Como funciona | Exemplo na câmera |
|---|---|---|
| **Corretiva** | Conserta depois que quebrou | Cai um galho na câmera e só então é feito o conserto |
| **Preventiva** | Faz manutenção em datas fixas | Limpar as lentes e checar o funcionamento a cada 3 meses |
| **Preditiva** | Acompanha o estado do equipamento e conserta antes de quebrar | O sistema percebe que a imagem está perdendo nitidez a cada semana e manda limpar a lente antes de a câmera ficar cega |

**O problema da preventiva:** entre uma data e outra, o equipamento pode quebrar. E, às vezes, a equipe vai até a rodovia sem precisar, porque o equipamento estava ótimo, o que gasta dinheiro e expõe a equipe ao trânsito.

**Por que a Motiva quer a preditiva:**
- **Os equipamentos duram mais**, porque os problemas são tratados no começo.
- **Mais segurança:** o equipamento não para de surpresa no pior momento (neblina, acidente, feriado).
- **Economia:** a equipe vai só quando precisa e já sabe o que levar.
- **Prioridade:** dá para saber qual equipamento consertar primeiro, que é o objetivo do CMA.

---

## 3. Frente 2 – Dados e nota de saúde

### 3.1 Opção A – O que o sistema guarda sobre cada equipamento

O CMA cuida da **saúde dos equipamentos**, não do trânsito. Por isso, ele não guarda o que o equipamento mede (a velocidade dos carros, por exemplo), e sim informações **sobre o próprio equipamento**.

| Informação | Como é registrada | Exemplo |
|---|---|---|
| **Identificação** | Tipo + número, com 4 dígitos para caber milhares de equipamentos | CAM-0001, MET-0001, TEL-0001 |
| **Tipo** | Câmera, estação meteorológica ou telefone de emergência | Câmera |
| **Localização** | Rodovia, quilômetro, sentido e coordenadas (para o mapa) | SP-999, km 12, sentido norte |
| **Condição** | Três estados: funcionando, apresenta problemas ou quebrado | Funcionando |
| **Histórico (ocorrências)** | Cada evento com data e hora: alarmes, consertos, inspeções, paradas | 15/11/2026 08:30 – alarme de perda de sinal |
| **Criticidade** | Nota de 1 a 5 que diz o quanto o equipamento importa naquele local | 4 |

Cada novo alarme ou conserto é **acrescentado** ao histórico, nunca apagado. Assim, é sempre possível saber o que aconteceu e por quê (rastreabilidade).

### 3.2 Criticidade (1 a 5)

Cada **tipo** de equipamento começa com uma nota, e o **local** pode aumentá-la. O máximo é 5.

| Equipamento | Nota inicial | Por quê |
|---|---|---|
| Câmera | 3 | É os "olhos" do centro de controle em toda a rodovia |
| Estação meteorológica | 2 | Importante para decisões de segurança, como fechar a serra ou acionar o comboio |
| Telefone de emergência | 2 | Onde há sinal de celular é pouco usado, mas vira o único canal de socorro em locais isolados |

**+1 ponto** para cada característica do local:
- **Trecho perigoso:** serra, curvas, neblina ou histórico de acidentes
- **Isolado ou sem sinal de celular:** não há outro equipamento cobrindo o trecho nem outra forma de pedir ajuda
- **Muito movimento:** um problema ali afeta muita gente

A condição e a criticidade são coisas diferentes. A **condição** diz como o equipamento está e muda quando ele piora. A **criticidade** diz o quanto o local é importante e só muda se o local mudar. Duas câmeras com o mesmo problema podem ter prioridades diferentes se uma estiver na serra e a outra na cidade.

### 3.3 Organização e consulta dos dados

- **Guardar:** os equipamentos ficam numa lista, e cada um tem sua identificação única. Um **dicionário** usa a identificação como chave, então dá para achar um equipamento direto, sem procurar um por um.
- **Buscar:** por identificação, a busca é direta pelo dicionário. Para achar todos os equipamentos de uma rodovia ou de um trecho, o sistema percorre a lista. Se a lista estiver **ordenada por quilômetro**, dá para usar **busca binária**: olha o meio da lista e descarta a metade que não interessa, repetindo até achar.
- **Ordenar:** a fila de atendimento é ordenada pela urgência da ação. Dentro da mesma ação, vem primeiro quem tem a **menor nota de saúde**.

**Como o sistema analisa cada equipamento** (algoritmo em pseudocódigo):

```
PARA CADA equipamento da lista FAÇA            ← repetição
    calcular as 4 notas parciais                ← funções
    nota_saude ← soma das notas com os pesos
    SE o equipamento está quebrado ENTÃO        ← condicional (trava)
        classe ← "Crítico"
    SENÃO SE nota_saude ≥ 75 ENTÃO
        classe ← "Normal"
    SENÃO SE nota_saude ≥ 50 ENTÃO
        classe ← "Atenção"
    SENÃO
        classe ← "Crítico"
    FIM SE
    ação ← consultar a tabela de prioridade (classe × criticidade)
FIM PARA
ordenar os equipamentos pela urgência da ação
```

### 3.4 Opção C – Nota de saúde (0 a 100)

A nota de saúde funciona como a nota final de uma matéria na escola: junta quatro fatores, cada um com seu peso.

```
Nota de saúde = Funcionamento × 0,40 + Alarmes × 0,30 + Manutenção × 0,20 + Idade × 0,10
```

| Fator | Peso | Como vira nota (0 a 100) | Por que tem esse peso |
|---|---|---|---|
| **Funcionamento** | 40% | % do tempo que ficou ligado no mês (ligado 95% → nota 95) | Equipamento desligado não serve para nada |
| **Alarmes** | 30% | Começa em 100 e perde 10 pontos por alarme no mês, com mínimo de 0 (3 alarmes → nota 70) | Sinal mais rápido de que algo está errado agora |
| **Manutenção** | 20% | Em dia = 100 · Atrasada = 50 · Muito atrasada = 0 | O atraso aumenta o risco, mas ainda não é falha |
| **Idade** | 10% | Começa em 100 e perde 10 pontos por ano de uso, com mínimo de 0 (4 anos → nota 60) | Muda devagar, é um fator de fundo |

**Classes:**

| Classe | Nota |
|---|---|
| 🟢 Normal | 75 a 100 |
| 🟡 Atenção | 50 a 74 |
| 🔴 Crítico | abaixo de 50 |

Escolhi 75 e 50, em vez de faixas iguais, para que o sistema avise **mais cedo**, que é a ideia da manutenção preditiva.

**Trava de segurança:** se o equipamento está **quebrado agora**, ele é **crítico**, não importa a nota. Sem essa regra, uma câmera nova e sem alarmes que ficou desligada metade do mês teria nota 80 e apareceria como normal, porque, numa média, as notas boas escondem a ruim.

#### Aplicação em três equipamentos simulados

| | CAM-0001 (câmera) | MET-0001 (estação) | TEL-0001 (telefone) |
|---|---|---|---|
| **Local** | SP-999, km 12, cidade | SP-999, km 45, serra com neblina | SP-999, km 52, serra sem sinal de celular |
| % do mês ligado | 95% | 90% | 70% |
| Alarmes no mês | 3 | 6 | 10 |
| Manutenção | Atrasada | Atrasada | Muito atrasada |
| Idade | 4 anos | 6 anos | 8 anos |
| Quebrado agora? | Não | Não | Não |

**Cálculo:**

| Fator | CAM-0001 | MET-0001 | TEL-0001 |
|---|---|---|---|
| Funcionamento (× 0,40) | 95 × 0,40 = 38 | 90 × 0,40 = 36 | 70 × 0,40 = 28 |
| Alarmes (× 0,30) | 70 × 0,30 = 21 | 40 × 0,30 = 12 | 0 × 0,30 = 0 |
| Manutenção (× 0,20) | 50 × 0,20 = 10 | 50 × 0,20 = 10 | 0 × 0,20 = 0 |
| Idade (× 0,10) | 60 × 0,10 = 6 | 40 × 0,10 = 4 | 20 × 0,10 = 2 |
| **Nota de saúde** | **75** | **62** | **30** |
| **Classe** | 🟢 Normal | 🟡 Atenção | 🔴 Crítico |
| **Criticidade** | 3 + 1 (movimento) = **4** | 2 + 1 (perigoso) = **3** | 2 + 1 (perigoso) + 1 (sem sinal) = **4** |

---

## 4. Frente 3 – Decisão, arquitetura e painel

### 4.1 Opção A – Regras de prioridade

A nota de saúde também mostra o **risco de falha**: quanto menor a nota, maior a chance de o equipamento quebrar. Assim, o sistema combina três informações para decidir a ação:
- **Condição:** a classe do equipamento (normal, atenção ou crítico)
- **Risco de falha:** a nota de saúde (quanto menor, mais perto de quebrar)
- **Criticidade:** o quanto o equipamento importa naquele local

A classe já resume a condição e o risco de falha, por isso a tabela abaixo cruza a **classe** com a **criticidade**. A criticidade é agrupada em baixa (1 ou 2), média (3) e alta (4 ou 5).

| | Criticidade baixa (1-2) | Criticidade média (3) | Criticidade alta (4-5) |
|---|---|---|---|
| 🟢 **Normal** | Monitorar | Monitorar | Monitorar |
| 🟡 **Atenção** | Inspecionar | Inspecionar | Programar manutenção |
| 🔴 **Crítico** | Programar manutenção | Priorizar atendimento | Priorizar atendimento |

| Ação | Prazo |
|---|---|
| Monitorar | Rotina |
| Inspecionar | Até 7 dias |
| Programar manutenção | Até 3 dias |
| Priorizar atendimento | Até 4 horas |

**A lógica das regras:**
- **Normal sempre fica em monitorar.** Se o equipamento está bem, não faz sentido mandar a equipe, não importa o lugar.
- **Em atenção, a criticidade decide.** Num local comum, basta alguém dar uma olhada. Num local importante, já se agenda o conserto.
- **Crítico quase sempre é urgente.** A exceção é um local de baixa importância, onde dá para agendar o conserto.

**Aplicação nos três equipamentos (fila de atendimento):**

| Ordem | Equipamento | Classe | Criticidade | Ação | Motivo |
|---|---|---|---|---|---|
| 1º | TEL-0001 | 🔴 Crítico | 4 | **Priorizar atendimento, até 4 h** | Nota 30, serra sem sinal de celular |
| 2º | MET-0001 | 🟡 Atenção | 3 | **Inspecionar, até 7 dias** | Nota 62, serra com neblina |
| 3º | CAM-0001 | 🟢 Normal | 4 | **Monitorar** | Nota 75, funcionando bem |

O telefone vem antes da estação, mesmo os dois estando na serra, por dois motivos: ele está em **pior estado** (nota 30 contra 62) e, sem sinal de celular, é **o único meio de alguém pedir ajuda** numa emergência. Se a estação falhar, a câmera e a equipe na pista ainda podem perceber a neblina.

### 4.2 Opção C – Arquitetura da solução

![Arquitetura do CMA](docs/img/arquitetura.svg)

| Etapa | O que faz |
|---|---|
| **1. Gerar** | Os equipamentos na rodovia enviam informações: se estão ligados, alarmes e leituras |
| **2. Receber e organizar** | Os dados chegam de vários sistemas e são padronizados (datas, nomes, dados faltando) |
| **3. Guardar** | Tudo vai para o banco de dados: o cadastro e o histórico, sempre com data e hora |
| **4. Calcular** | O sistema calcula a nota de saúde e a classe de cada equipamento |
| **5. Decidir** | As regras juntam a classe com a criticidade e definem a ação e o prazo |
| **6. Mostrar** | O painel mostra tudo ao gestor, e a equipe de manutenção é avisada |

**Ciclo fechado:** quando a equipe faz o conserto, essa informação **volta para o histórico** (etapa 3). Na próxima vez, a nota de manutenção passa a estar "em dia", e a nota de saúde sobe. É isso que deixa as decisões rastreáveis.

A ordem é sempre: **gerar → receber → guardar → calcular → decidir → mostrar.** O painel só pode vir no final porque ele mostra as informações e os cálculos que as etapas anteriores já fizeram.

### 4.3 Painel do gestor

| Área | O que mostra |
|---|---|
| **Topo** | Números rápidos, que se entendem em 2 segundos: quantos equipamentos estão críticos, quantos em atenção e a nota média da rede |
| **Mapa** | A localização de cada equipamento, com a cor da classe: 🟢 normal, 🟡 atenção, 🔴 crítico |
| **Gráfico de tendência** | A nota de saúde de cada equipamento ao longo do tempo, para ver quem está piorando |
| **Comparação das notas** | Barras com a nota de cada equipamento, do pior para o melhor |
| **Fila de atendimento** | A ordem de conserto, com a ação, o prazo e o motivo |
| **Detalhe do equipamento** | Última manutenção, alarmes recentes e histórico completo |

Os números ficam no topo porque, às 8h da manhã, o gestor precisa saber em segundos se há algo urgente. Os gráficos vêm logo abaixo, para quem quiser entender os detalhes.

---

## 5. O papel da análise computacional e da IA

**O que o sistema já faz (análise computacional):** calcula a nota de saúde com uma fórmula e decide a ação com regras claras. Qualquer pessoa consegue entender e conferir as contas.

**Onde a IA pode entrar no futuro:** com o histórico de meses ou anos, o sistema poderia **aprender sozinho** os padrões que antecedem uma falha. Por exemplo: "câmeras que dão alarmes desse tipo costumam quebrar duas semanas depois". Assim, ele passaria a **prever** falhas, e não só medir o estado atual.

**Decisão explicável:** o sistema deve sempre mostrar **o motivo** da decisão ("nota 30, local sem sinal de celular"), e não só a ordem ("conserte o TEL-0001"). Assim, o gestor entende, confia e pode discordar se souber de algo que o sistema não sabe. Numa rodovia, onde a segurança das pessoas está em jogo, uma decisão sem explicação é arriscada.

**Uso de IA neste trabalho:** usei um assistente de IA (Claude) para apoiar a pesquisa, organizar as ideias e formatar o documento. As escolhas dos equipamentos, dos dados, dos pesos, das classes, da criticidade e das regras foram discutidas e decididas por mim.

---

## 6. Plano para a Sprint 2

Na Sprint 2, o sistema será programado em **Python**, a linguagem usada no curso.

| Ordem | O que fazer | Tecnologia | Por quê nessa ordem |
|---|---|---|---|
| 1 | **Cadastro** dos equipamentos e do histórico | Python + SQLite (banco de dados simples) | Todo o resto depende dele: sem saber quais equipamentos existem e onde estão, não dá para calcular nada |
| 2 | **Cálculo** da nota de saúde e da classe | Python | Usa os dados do cadastro |
| 3 | **Regras** de prioridade e fila de atendimento | Python | Usa a classe calculada e a criticidade |
| 4 | **Painel** com números, mapa, gráficos e fila | Streamlit (cria telas web usando só Python) | Mostra o resultado de tudo |

Para testar, vou criar mais equipamentos simulados, com situações normais, de atenção e críticas.

---

## 7. Fontes

**Motiva e equipamentos**
- Motiva RioSP – *CCR RioSP instala painéis de mensagens na Rio-Santos*: https://rodovias.motiva.com.br/riosp/noticias/2024-06/ccr-riosp-instala-paineis-de-mensagens-na-rio-santos/
- Motiva RodoAnel – *Serviços (telefone de emergência)*: https://rodovias.motiva.com.br/rodoanel/servicos/
- ABC do ABC – *Monitoramento por câmeras traz mais segurança às rodovias concedidas*: https://abcdoabc.com.br/monitoramento-por-cameras-traz-mais-seguranca-as-rodovias-concedidas/
- CNN Brasil – *Tecnologia e resiliência garantem segurança nas estradas*: https://www.cnnbrasil.com.br/branded-content/nacional/tecnologia-e-resiliencia-garantem-seguranca-nas-estradas/
- Monitor Mercantil – *PMV: comunicação com condutores e pedestres*: https://monitormercantil.com.br/pmv-80-de-acidentes-sao-evitados-por-meio-da-comunicacao-com-condutores-e-pedestres/
- Portal do Trânsito – *Classificadores de veículos contribuem para o monitoramento das rodovias*: https://www.portaldotransito.com.br/noticias/artigo-classificadores-de-veiculos-contribuem-para-o-monitoramento-das-rodovias-2/
- ABC do ABC – *Estações meteorológicas reforçam segurança nas rodovias concedidas do Estado*: https://abcdoabc.com.br/estacoes-meteorologicas-reforcam-seguranca-nas-rodovias-concedidas-do-estado/
- ABC do ABC – *ARTESP: Estado de SP tem 294 trechos rodoviários sujeitos a neblina*: https://abcdoabc.com.br/artesp-estado-de-sp-tem-294-trechos-rodoviarios-sujeitos-a-neblina-na-malha-concedida/
- Bem Paraná – *Estações meteorológicas na BR-277*: https://www.bemparana.com.br/noticias/com-neblina-visibilidade-na-br-277-na-grande-curitiba-chegou-a-apenas-60-metros-e-indicou-perigo/
- Viva – *ARTESP vai incentivar a troca de telefones nas rodovias por antenas de internet*: https://viva.com.br/noticias/artesp-vai-incentivar-a-troca-de-telefones-nas-rodovias-por-antenas-de-internet.html
- ABC do ABC – *WhatsApp agiliza a comunicação e o atendimento aos usuários em rodovias paulistas*: https://abcdoabc.com.br/whatsapp-agiliza-a-comunicacao-e-atendimento-aos-usuarios-em-rodovias-paulistas/

**Especificações técnicas da ARTESP**
- Fiscalização das câmeras de CFTV: https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/10398f1e-965c-41a9-9034-4ac47798c2ab/download/et-surod-gefor-s-eqp-cftv.pdf
- Avaliação da estação meteorológica: https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/be72cfca-5cff-4ba6-982a-65735e12fb67/download/et-surod-gefor-s-opr-eqp-04-sca.pdf
- Sistema de comunicação com o usuário (Call Box): https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/de03f08f-a3f4-4363-bcef-7612c43a7b8b/download/et-surod-gefor-c-ope-rsc-sf.pdf
- Vistoria dos telefones de emergência: https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/b59e842a-cf00-4446-8071-6ae626c5c721/download/et-surod-gefor-s-ope-eqp-callbox.pdf

**Manutenção**
- ABNT – NBR 5462: Confiabilidade e mantenabilidade. Resumo em FM2S: https://www.fm2s.com.br/blog/nbr-5462
