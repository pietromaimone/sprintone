# CMA – Centro Inteligente de Monitoramento de Ativos Rodoviários

**Challenge FIAP 2026.2 – Motiva | Sprint 1: pesquisa e documentação**

> **Pergunta central:** como transformar dados de condição de ativos rodoviários em decisões de manutenção preditiva, rastreáveis e orientadas por risco?

---

## Equipe

| Nome | RM |
|---|---|
| Pietro Maimone | RM00000 |
| _Integrante 2_ | RM00000 |
| _Integrante 3_ | RM00000 |
| _Integrante 4_ | RM00000 |
| _Integrante 5_ | RM00000 |

**Nome da equipe:** _[preencher]_

---

## Sumário

1. [O problema e o contexto](#1-o-problema-e-o-contexto)
2. [Frente 1 – Contexto e problema](#2-frente-1--contexto-e-problema)
3. [Frente 2 – Base técnica e organização dos dados](#3-frente-2--base-técnica-e-organização-dos-dados)
4. [Frente 3 – Arquitetura e inteligência de decisão](#4-frente-3--arquitetura-e-inteligência-de-decisão)
5. [Painel operacional](#5-painel-operacional)
6. [O papel da análise computacional e da IA](#6-o-papel-da-análise-computacional-e-da-ia)
7. [Plano para a Sprint 2](#7-plano-para-a-sprint-2)
8. [Estrutura do repositório e como rodar](#8-estrutura-do-repositório-e-como-rodar)
9. [Fontes consultadas](#9-fontes-consultadas)

**Opções de aprofundamento escolhidas**

| Frente | Opções | Onde está |
|---|---|---|
| 1 – Contexto e problema | **A** (análise de equipamentos) e **C** (cenários operacionais) | Seções 2.4 e 2.5 |
| 2 – Base técnica e dados | **A** (estruturação dos dados), **B** (fluxograma de classificação) e **C** (índice de saúde) | Seções 3.1, 3.3 e 3.4 |
| 3 – Arquitetura e decisão | **A** (regras de priorização), **B** (regressão linear) e **C** (arquitetura) | Seções 4.1, 4.2 e 4.3 |

> Fizemos mais de uma opção por frente porque elas dependem umas das outras: o índice de saúde (2C) alimenta as regras (3A), que usam a tendência (3B) dentro da arquitetura (3C).

---

## 1. O problema e o contexto

A Motiva (antiga CCR, renomeada em abril de 2025) é a maior empresa de infraestrutura de mobilidade do Brasil e opera milhares de quilômetros de rodovias concedidas. Ao longo dessas rodovias há centenas de equipamentos que o Centro de Controle Operacional (CCO) usa para enxergar a pista, falar com o motorista e responder a emergências: câmeras (CFTV), painéis de mensagens variáveis (PMV), sensores de tráfego (SAT), estações meteorológicas (SCA) e telefones de emergência (Callbox).

**O problema, na nossa leitura:** hoje a informação sobre a saúde desses equipamentos está espalhada (alarmes num sistema, ordens de serviço em planilhas, cadastro em outro lugar). Isso gera três dores:

1. **Contar alarmes engana.** Uma câmera com 18 alarmes leves pode estar ótima; um PMV com poucos alarmes pode estar perdendo pixels todo dia.
2. **A manutenção é reativa.** A equipe descobre a falha quando o equipamento para, muitas vezes no pior momento (neblina, acidente, feriado).
3. **Falta um critério de prioridade.** Sem combinar *condição* com *impacto operacional*, um equipamento de pouco impacto pode passar na frente de outro que protege um trecho de serra.

**Nossa proposta:** o CMA junta os dados num só lugar, calcula um **Índice de Saúde (IS) de 0 a 100** por equipamento, olha a **tendência** desse índice ao longo do tempo e cruza com a **criticidade** do local para recomendar uma ação clara (*monitorar, inspecionar, programar manutenção ou priorizar atendimento*), sempre com a justificativa registrada.

> **Importante:** todos os dados desta Sprint são **simulados** pela equipe (rodovias fictícias RD-101 e RD-202), seguindo o funcionamento real dos equipamentos descrito nas fontes.

---

## 2. Frente 1 – Contexto e problema

### 2.1 Principais equipamentos e como contribuem para a segurança

As especificações técnicas da ARTESP listam como equipamentos operacionais das concessões itens como SAT, CFTV, PMV fixo e móvel, radar, Wi-Fi, Callbox e estação meteorológica. Todos se conectam ao CCO, que funciona como o "cérebro" da operação.

| Equipamento | Para que serve | Contribuição para segurança e continuidade |
|---|---|---|
| **CFTV** (câmeras) | Ver a pista em tempo real | Confirma acidentes, orienta o envio de socorro, acompanha filas e obras. Câmeras com análise inteligente de vídeo (CFTV-IVA) já detectam eventos automaticamente. |
| **PMV** (painéis) | Falar com o motorista na pista | Avisa sobre acidentes, neblina, obras, rotas alternativas e pedágio *free flow*. É o canal mais rápido de alerta preventivo. |
| **SAT** (sensores de tráfego) | Contar e classificar veículos, medir velocidade | Gera os dados de volume e nível de serviço; detecta congestionamento antes de alguém ligar. |
| **SCA** (estação meteorológica) | Medir chuva, vento, temperatura e visibilidade | Base de decisões como fechar a serra em chuva extrema ou acionar operação comboio com visibilidade abaixo de 100 m. |
| **Callbox** | Telefone de emergência na pista | Canal direto do usuário com o CCO, instalado em geral a cada quilômetro; essencial em trechos **sem sinal de celular**. |

### 2.2 Falhas possíveis, como identificá-las e o impacto

| Equipamento | Falhas típicas | Sinais que denunciam o problema | Impacto se ficar indisponível |
|---|---|---|---|
| CFTV | Perda de vídeo, falha no motor PTZ, lente suja/embaçada, falha de rede | Perda de pacotes, *frames* congelados, alarme de comunicação, imagem escura | CCO "cego" no trecho; atraso na confirmação de acidentes |
| PMV | LEDs/pixels queimados, falha da fonte, perda de comunicação, superaquecimento | % de pixels funcionais, temperatura interna, falha ao receber mensagem | Motorista não recebe alerta de neblina/acidente → risco de engavetamento |
| SAT | Laço indutivo rompido (obras, fresagem), falha do contador, energia | Faixa zerada, completude baixa dos registros, volumes incoerentes | Perda de dados de tráfego, indicadores regulatórios incompletos, congestionamento não detectado |
| SCA | Sensor descalibrado ou sujo (visibilímetro, pluviômetro), falha de transmissão | Leituras "travadas", desvio em relação a estações vizinhas, falta de dados | Decisões de fechamento/comboio tomadas sem medição confiável |
| Callbox | Bateria fraca, painel solar sujo, falha da linha, vandalismo | Tensão da bateria, teste automático de chamada sem sucesso | Usuário em emergência sem como pedir ajuda, especialmente em áreas sem celular |

### 2.3 Manutenção corretiva × preventiva × preditiva

A NBR 5462 (ABNT) é a norma brasileira que padroniza esses conceitos.

| Tipo | Quando acontece | Vantagem | Desvantagem | Exemplo rodoviário |
|---|---|---|---|---|
| **Corretiva** | Depois que o equipamento falha | Simples, sem planejamento | Para de surpresa; custo e risco altos | Trocar o laço do SAT depois que a faixa zerou |
| **Preventiva** | Em intervalos fixos (calendário) | Reduz falhas previsíveis | Pode trocar peça boa ou chegar tarde demais | Limpar câmeras a cada 90 dias |
| **Preditiva** | Quando os dados mostram degradação | Age na hora certa, antes da falha | Exige dados, sensores e análise | Agendar o PMV quando a % de pixels cai rápido |

**Por que acompanhar continuamente:** com monitoramento contínuo, a equipe deixa de perguntar "quebrou?" e passa a perguntar "quanto tempo falta para quebrar?". Na prática isso significa menos paradas surpresa, visitas de campo mais bem aproveitadas (cada deslocamento na rodovia custa caro e expõe a equipe) e histórico para provar ao poder concedente que os equipamentos estão sendo cuidados.

### 2.4 Opção A – Análise de equipamentos rodoviários

Aprofundamos cinco tipos. Para cada um, definimos qual **sinal técnico** o CMA vai monitorar, que é a variável que entra no índice de saúde (Seção 3.4).

| Tipo | Função | Principais problemas | Dados monitoráveis | Sinal técnico escolhido para o IS | Consequência da falha |
|---|---|---|---|---|---|
| **CFTV** | Monitorar visualmente a pista | Perda de vídeo, PTZ travado, rede | Status online, perda de pacotes, latência, alarmes | **Perda de pacotes (%)** – 0% vale 100, 10% vale 0 | CCO sem visão do trecho |
| **PMV** | Exibir mensagens ao motorista | Pixels queimados, fonte, comunicação | % pixels OK, temperatura, confirmação de mensagem | **Pixels funcionais (%)** – 100% vale 100, 90% vale 0 | Alerta não chega ao motorista |
| **SAT** | Medir volume, velocidade e classe | Laço rompido, contador, energia | Registros recebidos/esperados, faixas zeradas | **Completude dos registros (%)** | Dados de tráfego e indicadores perdidos |
| **SCA** | Medir condições do tempo | Sensor sujo/descalibrado, transmissão | Leituras por sensor, desvio entre estações | **Sensores íntegros / completude (%)** | Decisão de segurança sem dado confiável |
| **Callbox** | Chamada de emergência | Bateria, painel solar, linha | Tensão da bateria, autoteste de chamada | **Tensão da bateria (V)** – 12,8 V vale 100, 11,5 V vale 0 | Usuário sem canal de socorro |

> **Decisão da equipe:** cada tipo tem uma "linguagem" diferente (porcentagem, volts, pacotes). Por isso convertemos cada sinal técnico para uma nota de 0 a 100 com uma função linear própria. Assim, um PMV e um Callbox podem ser comparados na mesma escala.

### 2.5 Opção C – Cenários operacionais

Os três cenários abaixo usam equipamentos do nosso conjunto simulado. Os números completos estão em [`data/resultado_diagnostico.csv`](data/resultado_diagnostico.csv).

**Cenário 1 – Normal: câmera CFTV-0455 (trecho urbano, RD-202 km 5)**

| Dado | Valor |
|---|---|
| Disponibilidade 30 dias | 98,2% |
| Alarmes 30 dias | 18 leves, 0 médios, 0 graves |
| Perda de pacotes | 1,5% |
| Preventiva | em dia (30 de 90 dias) |
| **Índice de Saúde** | **79,9 → Normal** |
| Tendência | estável (b = −0,08/dia, R² = 0,07) |

- **Riscos:** baixo. Os 18 alarmes são leves (oscilações curtas de rede) e a câmera tem redundância no trecho.
- **Ação recomendada:** **monitorar**. Este é o caso do enunciado: *muitos alarmes sem risco imediato*.

**Cenário 2 – Atenção: painel PMV-0087 (aproximação de pedágio, RD-101 km 58)**

| Dado | Valor |
|---|---|
| Disponibilidade 30 dias | 93,5% |
| Alarmes 30 dias | 6 leves, 4 médios |
| Pixels funcionais | 95,5% |
| Preventiva | atrasada (150 de 120 dias) |
| Idade | 9,3 anos de 10 de vida útil |
| **Índice de Saúde** | **56,1 → Atenção** |
| Tendência | queda de −0,41/dia (cruza IS 40 em ~41 dias) |

- **Riscos:** o painel ainda funciona, mas perde pixels e está quase no fim da vida útil; a mensagem pode ficar ilegível.
- **Ação recomendada:** **programar manutenção (até 72 h)**: troca de módulos de LED e preventiva atrasada. Planejar a substituição no próximo ciclo de investimento.

**Cenário 3 – Crítico: Callbox CBX-1121 (trecho sem sinal de celular, RD-202 km 31)**

| Dado | Valor |
|---|---|
| Disponibilidade 30 dias | 88,0% |
| Alarmes 30 dias | 2 leves, 3 médios, 1 grave |
| Tensão da bateria | 11,8 V |
| Preventiva | muito atrasada (260 de 180 dias) |
| Idade | 12,4 anos (vida útil de 10) |
| **Índice de Saúde** | **37,6 → Crítico** |
| Criticidade | **5** (trecho crítico e sem redundância, já que não há celular) |

- **Riscos:** em uma emergência à noite, o usuário pode não conseguir pedir socorro.
- **Ação recomendada:** **priorizar atendimento (até 4 h)**: troca da bateria, limpeza do painel solar e teste de chamada. Incluir o equipamento no plano de substituição.

---

## 3. Frente 2 – Base técnica e organização dos dados

### 3.1 Opção A – O que compõe o cadastro e o histórico

Separamos os dados em **cinco entidades**. O cadastro muda pouco; leituras e alarmes chegam o tempo todo; ordens de serviço e diagnósticos formam o histórico rastreável.

![Modelo de dados do CMA](docs/img/modelo_dados.png)

| Entidade | Atributos principais | Frequência de atualização |
|---|---|---|
| **ATIVO** (cadastro) | `id_ativo`, tipo, fabricante, modelo, rodovia, km, sentido, latitude, longitude, data de instalação, vida útil, trecho crítico, redundância, criticidade, estado operacional | Rara (instalação, troca, mudança de estado) |
| **LEITURA** | `id_ativo`, data/hora, online, indicador técnico + unidade | Contínua (a cada 1 a 15 min) |
| **ALARME** | `id_ativo`, início/fim, código, severidade (leve/médio/grave), reconhecido | Por evento |
| **ORDEM_SERVICO** | `id_ativo`, tipo (corretiva/preventiva/preditiva/inspeção), abertura, conclusão, causa, solução, peças, custo | Por intervenção |
| **DIAGNOSTICO** | `id_ativo`, data/hora, 5 notas, IS, classe, inclinação, R², risco, ação, prazo, justificativa | A cada ciclo do CMA |

**Padrão de identificação:** `TIPO-NNNN` (ex.: `PMV-0087`). A localização usa rodovia + km + sentido, que é como a operação fala, mais latitude/longitude para o mapa.

**Exemplo de registro simulado** (formato JSON, como ficaria em uma API):

```json
{
  "id_ativo": "SCA-0031",
  "tipo": "SCA",
  "descricao": "Estação meteorológica com visibilímetro",
  "localizacao": {"rodovia": "RD-101", "km": 66.8, "sentido": "Ambos", "lat": -23.09, "lon": -46.78},
  "instalacao": "2020-11-15",
  "vida_util_anos": 10,
  "trecho_critico": true,
  "redundante": false,
  "criticidade": 5,
  "estado": "Operando",
  "condicao_30d": {
    "disponibilidade": 97.0,
    "alarmes": {"leves": 4, "medios": 2, "graves": 0},
    "indicador_tecnico": {"valor": 88.0, "unidade": "% sensores íntegros"}
  },
  "manutencao": {"dias_desde_preventiva": 95, "intervalo_preventiva_dias": 90}
}
```

O cadastro completo dos 8 equipamentos está em [`data/equipamentos_simulados.csv`](data/equipamentos_simulados.csv) e o histórico diário do índice em [`data/historico_indice_saude.csv`](data/historico_indice_saude.csv).

**Como consultar e atualizar:**
- **Consultar um ativo pelo ID:** dicionário (tabela *hash*) `ativos["PMV-0087"]`, com acesso em tempo constante, O(1).
- **Listar ativos de um trecho:** lista ordenada por km + **busca binária**, O(log n).
- **Atualizar:** cada nova leitura ou alarme é **acrescentada** (nunca sobrescrita) com data/hora, o que garante a rastreabilidade. Só o campo `estado` do cadastro é alterado, e a alteração também gera um registro no histórico.

### 3.2 Estruturas de dados, busca e ordenação

| Necessidade do CMA | Estrutura / algoritmo | Por quê |
|---|---|---|
| Achar um ativo pelo ID | Dicionário (`dict`) | Acesso direto O(1) |
| Achar ativos por km em uma rodovia | Lista ordenada + busca binária | O(log n): com 1.000 ativos, ~10 comparações |
| Ranking de ativos por risco | **Merge sort** | O(n log n), estável (empates mantêm a ordem) |
| Fila de atendimento | *Heap* (fila de prioridade) | Sempre entrega o mais urgente em O(log n) |
| Últimas leituras de um ativo | `deque` com tamanho máximo (janela móvel) | Guarda só os últimos N dias sem crescer sem limite |

No nosso script, a busca binária encontrou o `SCA-0031` (RD-101, km 66,8) em **2 passos**, e o *heap* devolveu o `CBX-1121` como o primeiro da fila.

```python
def busca_binaria(lista_ordenada, chave, campo):
    ini, fim = 0, len(lista_ordenada) - 1
    while ini <= fim:
        meio = (ini + fim) // 2
        valor = lista_ordenada[meio][campo]
        if valor == chave:
            return lista_ordenada[meio]
        if valor < chave:
            ini = meio + 1
        else:
            fim = meio - 1
    return None
```

### 3.3 Opção B – Algoritmo e fluxograma de classificação

Como **algoritmos, condicionais, repetições e funções** aparecem na solução:

- **Repetição:** a cada ciclo (ex.: 15 min), o CMA percorre todos os ativos (`for ativo in ativos`).
- **Funções:** cada nota é uma função pequena e testável (`nota_disponibilidade()`, `nota_alarmes()`, `normalizar_tecnico()`, `nota_manutencao()`, `nota_idade()`).
- **Condicionais:** travas de segurança, classificação por faixas e regras de ação (`if/elif/else`).

![Fluxograma de classificação](docs/img/fluxograma_classificacao.png)

**Variáveis de entrada:** disponibilidade (%), alarmes por severidade, indicador técnico, dias desde a preventiva, intervalo da preventiva, data de instalação, vida útil, estado operacional e alarme grave ativo.

**Regras de decisão:**

| Regra | Condição | Resultado |
|---|---|---|
| Trava de falha | `estado == "Falha"` | IS limitado a 20 |
| Trava de alarme grave | alarme grave ativo | IS limitado a 39 (cai em Crítico) |
| Normal | IS ≥ 70 | Funcionando bem |
| Atenção | 40 ≤ IS < 70 | Sinais de degradação |
| Crítico | IS < 40 | Risco de falha ou já em falha |

**Resultados esperados:** para cada ativo, uma linha com IS, classe e justificativa. No conjunto simulado: **5 Normais, 1 em Atenção e 2 Críticos**.

> **Por que as travas?** Média ponderada "esconde" problemas graves: um SAT completamente parado teria IS 26,9 só pela média, porque ainda tem nota boa de manutenção. A trava garante que **um equipamento parado nunca pareça razoável**. A IBM usa a mesma lógica nos modelos de pontuação do Maximo Health, em que um componente com defeito derruba a nota do ativo inteiro.

### 3.4 Opção C – Modelo matemático do Índice de Saúde (0 a 100)

#### Fórmula

$$IS = 0{,}30 \cdot D + 0{,}25 \cdot A + 0{,}20 \cdot T + 0{,}15 \cdot M + 0{,}10 \cdot I$$

Depois aplicam-se as travas: se em falha, `IS = mín(IS, 20)`; se houver alarme grave ativo, `IS = mín(IS, 39)`.

#### As cinco notas (todas de 0 a 100)

| Nota | O que mede | Função | Tipo de função e por quê |
|---|---|---|---|
| **D** – Disponibilidade | % do tempo online nos últimos 30 dias (*d*) | `D = (d − 80) / 20 × 100` (limitada a 0–100) | **Linear.** 100% → 100; 90% → 50; ≤ 80% → 0. Abaixo de 80% o equipamento já é considerado inoperante. |
| **A** – Alarmes | Alarmes ponderados: `a = 1·leves + 3·médios + 6·graves` | `A = 100 · e^(−0,04·a)` | **Exponencial decrescente.** Os primeiros alarmes pesam mais que os seguintes e a nota nunca fica negativa. a = 10 → 67; a = 25 → 37. |
| **T** – Sinal técnico | Indicador próprio do tipo (Seção 2.4) | Linear entre o "valor bom" e o "valor ruim" | **Linear por tipo**, para comparar equipamentos diferentes na mesma escala. |
| **M** – Manutenção em dia | `r = dias desde a preventiva / intervalo` | `M = 100` se r ≤ 1; `M = 100·(2 − r)` se 1 < r < 2; `0` se r ≥ 2 | **Linear por partes.** Sem penalidade dentro do prazo; zera quando o atraso chega ao dobro do intervalo. |
| **I** – Idade | `x = idade / vida útil` | `I = 100 · (1 − x²)` | **Quadrática.** O desgaste acelera no fim da vida: metade da vida → 75; fim da vida → 0. |

#### Justificativa dos pesos

| Peso | Motivo |
|---|---|
| D = 30% | Equipamento que não responde não serve ao CCO. É o efeito mais direto na operação. |
| A = 25% | Alarmes são o sinal mais rápido de problema, mas sozinhos enganam (Cenário 1). |
| T = 20% | Mostra a degradação **antes** da falha (pixels, bateria, pacotes). É o coração da preditiva. |
| M = 15% | Preventiva atrasada aumenta a chance de falha, mas não é falha. |
| I = 10% | Idade é um fator de fundo, que muda devagar. |

> Os pesos são uma **proposta inicial da equipe**. Na Sprint 2, pretendemos ajustá-los com o histórico de falhas (verificar se ativos com IS baixo realmente falharam mais).

#### Exemplo passo a passo – PMV-0087

| Nota | Cálculo | Valor |
|---|---|---|
| D | (93,5 − 80) / 20 × 100 | 67,5 |
| A | a = 6·1 + 4·3 = 18 → 100·e^(−0,72) | 48,7 |
| T | (95,5 − 90) / 10 × 100 | 55,0 |
| M | r = 150/120 = 1,25 → 100·(2 − 1,25) | 75,0 |
| I | x = 9,26/10 → 100·(1 − 0,857) | 14,3 |
| **IS** | 0,30·67,5 + 0,25·48,7 + 0,20·55 + 0,15·75 + 0,10·14,3 | **56,1 → Atenção** |

#### Aplicação nos 8 equipamentos simulados

| Ativo | Tipo | D | A | T | M | I | IS | Classe |
|---|---|---|---|---|---|---|---|---|
| CBX-1103 | Callbox | 98,0 | 96,1 | 92,3 | 100 | 76,8 | **94,6** | Normal |
| CFTV-0412 | CFTV | 95,5 | 92,3 | 92,0 | 100 | 49,0 | **90,0** | Normal |
| PMV-0102 | PMV | 94,0 | 81,9 | 70,0 | 100 | 42,2 | **81,9** | Normal |
| SCA-0031 | SCA | 85,0 | 67,0 | 88,0 | 94,4 | 63,7 | **80,4** | Normal |
| CFTV-0455 | CFTV | 91,0 | 48,7 | 85,0 | 100 | 84,0 | **79,9** | Normal |
| PMV-0087 | PMV | 67,5 | 48,7 | 55,0 | 75,0 | 14,3 | **56,1** | Atenção |
| CBX-1121 | Callbox | 40,0 | 50,7 | 23,1 | 55,6 | 0,0 | **37,6** | Crítico |
| SAT-0215 | SAT | 0,0 | 23,7 | 38,0 | 88,9 | 0,0 | **20,0** ¹ | Crítico |

¹ IS pela média = 26,9; limitado a 20 pela trava de falha.

![Comparação do índice de saúde](docs/img/comparacao_indice_saude.png)

---

## 4. Frente 3 – Arquitetura e inteligência de decisão

### 4.1 Opção C – Arquitetura da solução

![Arquitetura do CMA](docs/img/arquitetura_cma.png)

| Camada | Componentes | Responsabilidade |
|---|---|---|
| **1. Fontes** | CFTV, PMV, SAT, SCA, Callbox, planilhas de OS | Gerar leituras, alarmes e registros de manutenção |
| **2. Aquisição e integração** | Coletores/API (SNMP, MQTT, importação CSV) + validação | Receber os dados e padronizar unidades, IDs e datas; remover duplicados; marcar dados faltantes |
| **3. Armazenamento** | Cadastro, séries de condição, histórico de manutenção | Guardar tudo com data/hora, sem apagar nada (rastreabilidade) |
| **4. Processamento e diagnóstico** | Cálculo do IS, classificação, regressão | Transformar dados brutos em condição e tendência |
| **5. Inteligência de decisão** | Risco, motor de regras, fila priorizada | Cruzar condição × tendência × criticidade e recomendar ação, prazo e justificativa |
| **6. Apresentação** | Painel e alertas | Mostrar a situação aos gestores e avisar o CCO e a equipe de campo |

**Fluxo da informação:** o equipamento envia uma leitura → o coletor recebe → a validação padroniza → o dado é gravado → o processamento recalcula o IS e a tendência → o motor de regras define a ação → o painel e os alertas são atualizados → a equipe executa a OS → **a OS volta para o histórico** e afeta o próximo cálculo (nota M). É esse ciclo fechado que torna a decisão **rastreável**.

### 4.2 Opção B – Análise de tendência com regressão linear simples

O IS diz **como o equipamento está hoje**. A regressão diz **para onde ele está indo**.

**Variáveis:**
- **x** = dia (1 a 14, janela dos últimos 14 dias)
- **y** = Índice de Saúde naquele dia
- Modelo: **ŷ = a + b·x**, em que **b** é a inclinação (pontos de IS ganhos ou perdidos por dia)

**Fórmulas (mínimos quadrados):**

$$b = \frac{\sum (x_i - \bar{x})(y_i - \bar{y})}{\sum (x_i - \bar{x})^2} \qquad a = \bar{y} - b\,\bar{x}$$

**R²** (de 0 a 1) mostra o quanto a reta explica os dados. **Dias até o limite** = (40 − a) / b − x_atual.

**Exemplo com dados – PMV-0102 ("aparentemente estável")**

| Dia | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IS | 97,7 | 98,6 | 99,0 | 98,4 | 95,2 | 93,5 | 90,2 | 89,3 | 88,9 | 88,1 | 86,8 | 84,1 | 81,9 | 81,9 |

Resultado: **ŷ = 101,76 − 1,44·x**, com **R² = 0,96**.

- Hoje o PMV-0102 tem IS 81,9, ou seja, **Normal**. Olhando só a foto do dia, ninguém se preocuparia.
- Mas ele perde **1,44 ponto por dia**. Mantido o ritmo, entra em **Atenção em ~8 dias** e em **Crítico em ~29 dias**.
- Ele fica antes da serra (criticidade 5) e avisa sobre neblina. **É exatamente o caso do enunciado: o equipamento aparentemente estável com sinais de degradação.**

![Tendência e regressão](docs/img/tendencia_regressao.png)

**Decisões da equipe sobre a regressão:**
- **Janela de 14 dias:** curta o bastante para captar uma degradação recente e longa o bastante para não reagir a um dia ruim isolado.
- **R² mínimo de 0,6:** se a reta não explica bem os dados (ex.: CFTV-0412, R² = 0,06), a tendência é ignorada. Isso evita alarme falso por ruído.
- **Limitação:** a regressão linear supõe queda em ritmo constante. Falhas súbitas (raio, colisão, vandalismo) não são previsíveis por ela; para essas, valem os alarmes e as travas.

### 4.3 Opção A – Regras de diagnóstico e priorização

#### Criticidade operacional (C, de 1 a 5)

| Fator | Pontos |
|---|---|
| Base por tipo: CFTV, PMV, SCA, Callbox = 3; SAT = 2 | 2 ou 3 |
| Trecho crítico (serra, neblina, histórico de acidentes) | +1 |
| Sem redundância (nenhum outro equipamento cobre a função; Callbox sem sinal de celular) | +1 |

> O SAT tem base menor porque sua falha afeta **dados**, e não diretamente a segurança imediata do usuário.

#### Risco (0 a 100)

$$Risco = (100 - IS) \times \frac{C}{5}$$

A lógica clássica é **risco = probabilidade × impacto**: (100 − IS) representa a chance de falha e C/5, o impacto.

#### Ação recomendada

| Risco | Ação | Prazo |
|---|---|---|
| < 15 | **Monitorar** | Rotina |
| 15 a 29 | **Inspecionar** | Até 7 dias |
| 30 a 49 | **Programar manutenção** | Até 72 h |
| ≥ 50 | **Priorizar atendimento** | Até 4 h |

**Ajustes que mudam a ação:**
1. **Falha em ativo com C ≥ 4** → sempre *Priorizar atendimento*.
2. **Tendência cruza IS 40 em até 30 dias** (com R² ≥ 0,6) → sobe **um nível**.
3. **Inclinação ≤ −1,0 ponto/dia** → registrado como *degradação acelerada* na justificativa.

![Matriz de priorização](docs/img/matriz_priorizacao.png)

#### Aplicação das regras (fila final, ordenada por risco)

| # | Ativo | IS | C | Risco | Tendência (b/dia; R²) | Ação | Prazo | Justificativa |
|---|---|---|---|---|---|---|---|---|
| 1 | CBX-1121 | 37,6 | 5 | 62,4 | −0,77; 0,91 | **Priorizar atendimento** | 4 h | Risco 62,4 em trecho sem celular |
| 2 | SAT-0215 | 20,0 | 3 | 48,0 | −1,58; 0,98 | **Programar manutenção** | 72 h | Em falha, mas C = 3; degradação acelerada |
| 3 | PMV-0087 | 56,1 | 4 | 35,1 | −0,41; 0,70 | **Programar manutenção** | 72 h | Risco 35,1 |
| 4 | SCA-0031 | 80,4 | 5 | 19,6 | −0,89; 0,90 | **Inspecionar** | 7 dias | Risco 19,6 (cruza IS 40 em ~45 dias) |
| 5 | PMV-0102 | 81,9 | 5 | 18,1 | −1,44; 0,96 | **Programar manutenção** | 72 h | Cruza IS 40 em 29 dias → subiu de nível; degradação acelerada |
| 6 | CFTV-0455 | 79,9 | 3 | 12,1 | estável | **Monitorar** | rotina | Muitos alarmes leves, sem risco |
| 7 | CFTV-0412 | 90,0 | 5 | 10,0 | estável | **Monitorar** | rotina | Saudável |
| 8 | CBX-1103 | 94,6 | 3 | 3,3 | estável | **Monitorar** | rotina | Saudável |

**O que essa tabela mostra:**
- **O SAT parado não é o primeiro da fila.** Ele tem o pior IS, mas o Callbox sem sinal de celular coloca vidas em risco. Priorizar por risco, e não só por condição, é a decisão central do CMA.
- **O PMV-0102 subiu de "Inspecionar" para "Programar manutenção" por causa da tendência,** mesmo com IS 82. Sem a regressão, ele seria descoberto só depois de falhar.
- **A CFTV-0455, com 18 alarmes, ficou em "Monitorar".** Volume de alarmes, sozinho, não define prioridade.

---

## 5. Painel operacional

![Protótipo do painel](docs/img/prototipo_painel.png)

*Protótipo gerado pelo script com os dados simulados. Na Sprint 2, ele será interativo.*

| Área do painel | O que mostra | Para quem / para quê |
|---|---|---|
| **Indicadores (KPIs)** | Total de ativos, quantos em Crítico e em Atenção, IS médio da rede | Gestor: visão geral em 5 segundos |
| **Mapa** | Ativos nas rodovias; **cor = condição**, **tamanho = criticidade** | Ver concentrações de problemas por trecho e planejar rotas de equipe |
| **Gráfico de tendências** | IS diário + reta de regressão + projeção, com linhas em 70 e 40 | Ver quem está piorando antes de virar crítico |
| **Comparação de índices** | Barras ordenadas por IS, coloridas pela classe | Comparar ativos e tipos (ex.: todos os PMVs) |
| **Fila de atendimento** | Ativo, IS, C, risco, ação e prazo | Equipe de manutenção: o que fazer primeiro |
| **Detalhe do ativo** (Sprint 2) | As 5 notas, alarmes recentes, histórico de OS e justificativa | Auditoria e rastreabilidade da decisão |

**Filtros previstos:** rodovia, tipo de equipamento, classe, faixa de km e período.

---

## 6. O papel da análise computacional e da IA

| Etapa | O que o computador faz | Técnica |
|---|---|---|
| Organização | Padroniza e guarda os dados de várias fontes | Estruturas de dados, validação |
| Diagnóstico | Calcula o IS e classifica | Funções matemáticas e regras (`if/else`) |
| Previsão | Estima quando o ativo vai ficar crítico | Regressão linear simples |
| Decisão | Ordena e recomenda ações | Matriz de risco, ordenação, fila de prioridade |

**Onde entra a Inteligência Artificial:**
- **Hoje (Sprint 1):** usamos a forma mais simples e explicável de aprendizado a partir de dados, a **regressão linear**, que "aprende" a tendência a partir do histórico.
- **Próximos passos:** com histórico real de falhas, será possível treinar modelos que estimam a **probabilidade de falha** (ex.: regressão logística, árvores de decisão) e detectar **anomalias** (leituras fora do padrão comparando estações vizinhas). As câmeras com análise de vídeo já usam visão computacional em concessões brasileiras.

**Princípio da equipe: decisão explicável.** Toda recomendação sai com a justificativa ("risco 18,1; tendência cruza IS 40 em 29 dias"). O gestor sabe **por que** o sistema sugeriu algo e pode discordar. Preferimos regras transparentes a uma "caixa-preta", porque decisões de manutenção afetam a segurança e precisam ser auditáveis pela concessionária e pelo poder concedente.

**Uso de IA neste trabalho:** usamos assistentes de IA para apoiar a organização das ideias, revisar o texto e gerar partes do código. A escolha das variáveis, dos pesos, das travas, dos limites e das regras de priorização foi discutida e definida pela equipe, e todas as fontes foram verificadas.

---

## 7. Plano para a Sprint 2

### Funcionalidades a desenvolver

1. **Base de dados** em SQLite com as 5 entidades da Seção 3.1.
2. **Gerador de dados simulados** mais rico: 50 ou mais ativos, 90 dias de leituras a cada 15 min, alarmes e OS.
3. **Módulo de cálculo** (IS, classificação, regressão, risco, regras), aproveitando o `cma_sprint1.py`, com **testes automatizados**.
4. **API** para consultar ativos, diagnósticos e fila.
5. **Painel interativo** com mapa, tendências, comparação, fila e detalhe do ativo.
6. **Validação do modelo:** verificar com o histórico simulado se ativos com IS baixo de fato falharam mais e ajustar os pesos.

### Sequência de implementação

| Semana | Entrega |
|---|---|
| 1 | Modelo de dados no SQLite + gerador de dados simulados |
| 2 | Módulo de cálculo refatorado + testes (`pytest`) |
| 3 | API com os endpoints principais |
| 4 | Painel: KPIs, mapa e fila |
| 5 | Painel: tendências, comparação e detalhe do ativo |
| 6 | Validação dos pesos, ajustes e documentação final |

### Tecnologias escolhidas

| Necessidade | Tecnologia | Por quê |
|---|---|---|
| Linguagem | **Python** | Usada no curso; bibliotecas fortes de dados |
| Dados e cálculos | **pandas**, **NumPy** | Manipulação de séries temporais e regressão |
| Banco | **SQLite** | Simples, sem servidor, suficiente para o protótipo |
| API | **FastAPI** | Rápida de escrever e gera documentação automática |
| Painel | **Streamlit** + **Plotly** + **Folium** | Painel web em Python, com gráficos interativos e mapa |
| Testes | **pytest** | Garante que fórmulas e regras não quebrem ao mudar o código |
| Versionamento | **Git + GitHub** | Histórico e trabalho em equipe |

---

## 8. Estrutura do repositório e como rodar

```
├── README.md                          ← este documento
├── src/
│   └── cma_sprint1.py                 ← prova de conceito: IS, regras, regressão, gráficos
├── data/
│   ├── equipamentos_simulados.csv     ← cadastro + condição dos 8 ativos
│   ├── historico_indice_saude.csv     ← 30 dias de IS por ativo
│   └── resultado_diagnostico.csv      ← saída do CMA (IS, risco, ação, justificativa)
└── docs/
    ├── diagramas/                     ← fontes dos diagramas (Graphviz .dot)
    └── img/                           ← diagramas e gráficos usados no README
```

**Para reproduzir os números e os gráficos:**

```bash
pip install numpy matplotlib
python src/cma_sprint1.py
```

**Para redesenhar os diagramas** (requer Graphviz):

```bash
dot -Tpng docs/diagramas/arquitetura_cma.dot -o docs/img/arquitetura_cma.png
```

> A Sprint 1 não exige código. O script existe para **provar que as fórmulas e as regras funcionam** e para gerar os números deste documento de forma reproduzível.

---

## 9. Fontes consultadas

**Motiva e setor**
- Gazeta de S.Paulo. *Maior empresa de infraestrutura de mobilidade do Brasil muda de nome após 25 anos.* https://www.gazetasp.com.br/cotidiano/maior-empresa-de-infraestrutura-de-mobilidade-do-brasil-muda-de-nome/1153345
- NeoFeed. *A CCR agora é Motiva, mas isso vai além de um rebranding.* https://neofeed.com.br/brand-stories/apresentado-por-motiva/a-ccr-agora-e-motiva-mas-isso-vai-alem-de-um-rebranding
- Investidor10. *Ex-CCR, Motiva vai investir mais de R$ 1 bi em inovação.* https://investidor10.com.br/noticias/ex-ccr-motiva-motv3-vai-investir-mais-de-r-1-bi-em-inovacao-veja-o-que-esperar-115656/
- Motiva – RioSP. *CCR RioSP instala painéis de mensagens na Rio-Santos.* https://rodovias.motiva.com.br/riosp/noticias/2024-06/ccr-riosp-instala-paineis-de-mensagens-na-rio-santos/
- Motiva – RodoAnel. *Serviços.* https://rodovias.motiva.com.br/rodoanel/servicos/
- FIAP / Motiva. *Apresentação oficial do Challenge 2026.2.*

**Equipamentos e regulação (ARTESP e ANTT)**
- ARTESP. *ET-SUROD-GEFOR-C-IMP – Homologação de implantação de veículos, equipamentos e sistemas.* https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/a59201c5-2384-4c01-b59a-609ddf08dccc/download/et-surod-gefor-c-imp.pdf
- ARTESP. *ET-SUROD-GEFOR-S-EQP-CFTV – Fiscalização das câmeras de CFTV.* https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/10398f1e-965c-41a9-9034-4ac47798c2ab/download/et-surod-gefor-s-eqp-cftv.pdf
- ARTESP. *ET-SUROD-GEFOR-C-SAU-CFTV-IVA – Inspeção de tráfego por CFTV com análise inteligente de vídeo.* https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/28321133-b4aa-4652-8749-b7dc63171969/download/et-surod-gefor-c-sau-cftv-iva.pdf
- ARTESP. *ET-SUROD-GEFOR-C-OPE-PMVf – Veiculação de mensagens em PMV fixos.* https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/7ac2e45a-68fa-43b4-9664-580be0915546/download/et-surod-gefor-c-ope-pmvf.pdf
- ARTESP. *ET-SUROD-GEFOR-C-CAD-EQP-01/06 – Cadastro de PMV.* https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/32c364ef-ac39-42ee-a9a3-3a7ce06b3ae8/download/et-surod-gefor-c-cad-eqp-01-06.pdf
- ARTESP. *ET-SUROD-GEFOR-C-CAD-EQP-02/06 – Cadastro de Sensores Automáticos de Tráfego (SAT).* https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/9c16f833-d195-4b5b-84b1-dbb47d50e862/download/et-surod-gefor-c-cad-eqp-02-06.pdf
- ARTESP. *ET-SUROD-GEFOR-S-OPR-EQP-04-SCA – Avaliação do Subsistema de Controle Ambiental (estação meteorológica).* https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/be72cfca-5cff-4ba6-982a-65735e12fb67/download/et-surod-gefor-s-opr-eqp-04-sca.pdf
- ARTESP. *ET-SUROD-GEFOR-C-OPE-RSC-SF – Sistema de comunicação com o usuário (inclui Call Box).* https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/de03f08f-a3f4-4363-bcef-7612c43a7b8b/download/et-surod-gefor-c-ope-rsc-sf.pdf
- ARTESP. *ET-SUROD-GEFOR-S-OPE-EQP-CALLBOX – Vistoria do sistema de telefones de emergência.* https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/b59e842a-cf00-4446-8071-6ae626c5c721/download/et-surod-gefor-s-ope-eqp-callbox.pdf
- ARTESP. *ET-SUROD-GEFOR-C-FOE – Fiscalização da operacionalidade de equipamentos.* https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/9037ae9c-f765-47cf-908c-be8625d9c162/download/et-surod-gefor-c-foe.pdf
- ANTT – Dados Abertos. *Dados sobre os PMVs.* https://dados.antt.gov.br/dataset/pmv
- ANTT – Dados Abertos. *Tráfego de veículos SAT* (estrutura dos registros de volume). https://dados.antt.gov.br/dataset/volume-sat
- ANTT. *Workshop RDT 2022 – Visão computacional na BR-116 (Arteris/IBM).* https://www.gov.br/antt/pt-br/assuntos/rodovias/recursos-para-desenvolvimento-tecnologico-rdt/workshops-rdt/2022/apresentacoes/apresentacao-3-arteris-visao-computacional.pdf
- ABC do ABC. *Estações meteorológicas reforçam segurança nas rodovias concedidas do Estado.* https://abcdoabc.com.br/estacoes-meteorologicas-reforcam-seguranca-nas-rodovias-concedidas-do-estado/
- ABC do ABC. *ARTESP: Estado de SP tem 294 trechos rodoviários sujeitos a neblina.* https://abcdoabc.com.br/artesp-estado-de-sp-tem-294-trechos-rodoviarios-sujeitos-a-neblina-na-malha-concedida/

**Manutenção e gestão de ativos**
- ABNT. *NBR 5462 – Confiabilidade e mantenabilidade.* Resumo em: FM2S, *NBR 5462: tipos de manutenção.* https://www.fm2s.com.br/blog/nbr-5462
- USP – e-Disciplinas. *Planejamento e Controle da Manutenção (LOQ4263, Aula I).* https://edisciplinas.usp.br/pluginfile.php/9020290/mod_resource/content/2/LOQ4263%20-Aula%20I.pdf
- IBM. *Maximo Asset Health Insights – product overview.* https://www.ibm.com/support/knowledgecenter/en/SSYKK9_7.6.0.2/com.ibm.ah.doc/overview/c_prod_overview.html
- IBM Maximo Labs. *Asset Health Scoring.* https://ibm.github.io/maximo-labs/apm_8.7/health_score
- IBM Community. *IBM Maximo Health 9.2 – AIM models.* https://community.ibm.com/community/user/blogs/shaurya-sandoo/2026/08/12/ibm-maximo-health-92-aim-models

**Referências técnicas**
- Documentação Python: https://docs.python.org/pt-br/3/ (estruturas de dados, `heapq`, `collections.deque`)
- NumPy – `polyfit` (usado para conferir a regressão implementada manualmente): https://numpy.org/doc/stable/reference/generated/numpy.polyfit.html
