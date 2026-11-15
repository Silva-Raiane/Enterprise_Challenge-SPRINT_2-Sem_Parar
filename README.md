# FIAP - Faculdade de Informática e Administração Paulista

<p align="center">
<a href="https://www.fiap.com.br/">
  <img src="../../assets/logo-fiap.png"
       alt="FIAP - Faculdade de Informática e Administração Paulista"
       width="40%">
</a>
</p>

<br>

# ENTERPRISE CHALLENGE - SEM PARAR EMPRESAS
## Calculadora de Redução de Custos de Frota

## Nome do grupo
`[NOME DO GRUPO]`

## 👨‍🎓 Integrantes:
- <a href="https://www.linkedin.com/in/raiane-sirlene-silva/">Raiane Sirlene da Silva</a> — RM 575984
- `[Integrante 2]` — RM `[ ]`
- `[Integrante 3]` — RM `[ ]`
- `[Integrante 4]` — RM `[ ]`
- `[Integrante 5]` — RM `[ ]`

## 👩‍🏫 Professores:
### Tutor(a)
- `[Nome do tutor]`
### Coordenador(a)
- `[Nome do coordenador]`

> **Participação no prêmio Sem Parar:** `[ ] O grupo aceita concorrer` / `[ ] O grupo NÃO deseja concorrer (solução mantida em sigilo)`

---

## 📜 Descrição

O gestor de frota recebe os custos da operação espalhados: abastecimento numa planilha, pedágio no extrato da tag, manutenção no sistema da oficina, multas em relatórios e impostos no financeiro. Ele tem os dados, mas não consegue responder rápido a duas perguntas: **quanto a minha operação realmente custa** e **onde ela está menos eficiente do que deveria**.

A **Calculadora de Redução de Custos de Frota** recebe esses arquivos em formatos diferentes, padroniza tudo em uma base única, calcula indicadores (custo por km, consumo em km/l, peso de cada categoria), compara cada veículo com **veículos semelhantes** (benchmark justo por porte e tipo de uso) e aponta as ineficiências. Nas próximas etapas, o diagnóstico vira **economia estimada em R$** e **recomendações**, ligadas às soluções da Sem Parar Empresas quando fizer sentido (Multiabastece, Tag, Gestor de Multas, Gestão de Manutenção).

> **Evolução:** a Sprint 1 foi entregue de forma enxuta (base de dados, User Stories e arquitetura). A **Sprint 2** transformou esse planejamento em um fluxo funcional: ingestão → qualidade → benchmark → gap → diagnóstico por regras e por modelo, mais a telemetria do ESP32 no Wokwi.

## 🎬 Vídeo da Sprint 2
`[link do YouTube (não listado)]`

---

## 👥 Usuários e necessidades

| Perfil | Necessidade principal | O que a solução entrega |
|---|---|---|
| **Gestor de Frota** | Saber onde está perdendo dinheiro, veículo por veículo | Ranking de gaps por veículo e por categoria, alertas de anomalia |
| **CFO / Liderança** | Visão do custo total e do impacto financeiro | Custo total consolidado, R$/km por grupo, economia potencial (Sprint 3) |
| **Sem Parar Empresas** | Gerar leads qualificados e melhorar benchmarks | Oportunidades ligadas ao portfólio; base de benchmarks que melhora com o uso |

## 📌 User Stories selecionadas

> ⚠️ Ajustar o código de cada história (`US-xx`) para a numeração oficial da lista da Sem Parar Empresas.

| ID | Como… | Quero… | Para… | Como a solução atende | Sprint |
|---|---|---|---|---|---|
| US-01 | Gestor de Frota | enviar meus custos em formatos diferentes | não ter que consolidar à mão | Ingestão CSV/TXT/JSON + normalização | 2 |
| US-02 | Gestor de Frota | ver o custo total por veículo e por categoria | saber quanto a operação custa | Base padronizada + indicadores | 2 |
| US-03 | Gestor de Frota | comparar meus veículos com referências | saber se estou acima do normal | Benchmark por grupo (porte + uso) | 2 |
| US-04 | Gestor de Frota | saber quais veículos/categorias atacar primeiro | priorizar ações | Gap de eficiência + ranking + classificação | 2 |
| US-05 | Gestor de Frota | ser avisado de dados errados ou incompletos | confiar no diagnóstico | Verificações de qualidade + nível de confiança | 2 |
| US-06 | Gestor de Frota | detectar uso anormal do veículo | corrigir comportamento na operação | Telemetria ESP32 + alertas | 2 |
| US-07 | CFO / Liderança | ver a economia potencial em R$ | decidir onde investir | Estimativa de economia | 3 |
| US-08 | Gestor de Frota | receber recomendações práticas | saber o próximo passo | Motor de recomendações | 3 |
| US-09 | Sem Parar Empresas | ligar ineficiências a produtos do portfólio | gerar leads qualificados | Mapeamento ineficiência → solução | 3 |

---

## 🗂️ Dados

- **Padrão de dados, regras de qualidade e indicadores:** [`docs/padrao_dados.md`](docs/padrao_dados.md)
- **Gabarito dos erros e ineficiências inseridos de propósito:** [`docs/gabarito_dados_simulados.md`](docs/gabarito_dados_simulados.md)

Base simulada: **30 veículos**, **6 meses** (mai–out/2026), **3 perfis de frota**:

| Grupo | Veículos | Exemplo de modelo |
|---|---|---|
| Leve urbano | 12 | Fiat Fiorino |
| Médio misto | 10 | VW Delivery (VUC) |
| Pesado rodoviário | 8 | Volvo FH 460 |

| Arquivo (`data/raw/`) | Simula | Formato |
|---|---|---|
| `cadastro_frota.csv` | Cadastro da frota | CSV |
| `combustivel.csv` | Extrato de abastecimento | CSV |
| `manutencao.json` | Sistema de oficinas | JSON |
| `pedagio.txt` | Extrato da tag | Texto `;` |
| `multas.csv` | Relatório de infrações | CSV `;` |
| `impostos.json` | IPVA e licenciamento | JSON |

## 🔎 Proposta de diagnóstico

1. **Consolidar:** todos os custos viram linhas no mesmo padrão, com origem rastreável.
2. **Medir:** R$/km, km/l e % por categoria, por veículo e por mês.
3. **Comparar:** cada veículo contra a **mediana do seu grupo** (nunca leve contra pesado).
4. **Classificar:** por regras de gap (*eficiente / atenção / ineficiente*) e por um modelo supervisionado introdutório; depois, comparar os dois.
5. **Orientar:** quando faltar dado, informar o nível de confiança e o que precisa ser enviado.

## 🏗️ Arquitetura

Detalhes, módulos e tratamento de dados incompletos: [`docs/arquitetura.md`](docs/arquitetura.md)

```mermaid
flowchart LR
    A[Arquivos de entrada<br/>CSV · TXT · JSON · ESP32] --> B[Ingestão e<br/>normalização]
    B --> C[Verificações<br/>de qualidade]
    C --> D[Indicadores e<br/>benchmark]
    D --> E[Gap de<br/>eficiência]
    E --> F[Diagnóstico<br/>regras + ML]
    F -.Sprint 3.-> G[Economia R$ e<br/>recomendações]
```

---

# 🚀 Sprint 2 — Inteligência e Diagnóstico

Demonstração passo a passo: [`src/sprint2_demo.ipynb`](src/sprint2_demo.ipynb) · Pipeline: `python src/main.py`

```mermaid
flowchart LR
    A[data/raw<br/>CSV · TXT · JSON] --> B[ingestao.py]
    T[ESP32 Wokwi<br/>Monitor Serial] --> T2[telemetria.py]
    B --> C[normalizacao.py<br/>padrão único]
    C --> D[qualidade.py<br/>Q1–Q9]
    D --> E[indicadores.py<br/>km · km/l · R$/km]
    E --> F[benchmark.py<br/>mediana do grupo · gap · ranking]
    F --> G[diagnostico_regras.py]
    F --> H[modelo_eficiencia.py<br/>árvore de decisão]
    G & H & T2 --> I[diagnostico_final.csv]
```

## 1. Telemetria e detecção de anomalias (ESP32 / Wokwi)

- Código: [`src/esp32/sketch.ino`](src/esp32/sketch.ino) · Circuito: [`src/esp32/diagram.json`](src/esp32/diagram.json) · Guia e roteiro de teste: [`docs/esp32_wokwi.md`](docs/esp32_wokwi.md)
- Projeto no Wokwi: `[link do Wokwi]` · Imagem do circuito: `docs/img/circuito_wokwi.png`
- 4 potenciômetros (velocidade, RPM, combustível, temperatura), botão para trocar o veículo, LED verde/vermelho e buzzer. Uma linha CSV a cada 2 s no Monitor Serial com o `id_veiculo`.
- Anomalias por `if`: velocidade e RPM acima do limite **do porte**, temperatura > 105 °C, queda brusca de combustível parado e marcha lenta prolongada.
- Leituras: [`data/telemetria/telemetria_esp32.csv`](data/telemetria/telemetria_esp32.csv)

![Anomalias](docs/img/05_anomalias_telemetria.png)

A telemetria **explica** parte do diagnóstico: o VEI-026 (pior custo/km dos pesados) roda com RPM fora da faixa econômica, e o VEI-004 (consumo 29% pior) passa muito tempo em marcha lenta.

## 2. Ingestão e normalização

| Fonte | Formato | Desafio de normalização |
|---|---|---|
| `combustivel.csv` | CSV `,` | data ISO, ponto decimal |
| `manutencao.json` | JSON aninhado | data `dd/mm/aaaa`, tipo com grafias diferentes |
| `pedagio.txt` | texto `;` com cabeçalho e rodapé | `R$ 12,40`, identifica por **placa** |
| `multas.csv` | CSV `;` | colunas com acento, vírgula decimal, placa |
| `impostos.json` | JSON | valor **anual** → rateado ÷ 12 por mês |

Saída: [`custos_padronizados.csv`](data/processed/custos_padronizados.csv) (e `.json`), 5.215 lançamentos, campos descritos em [`docs/padrao_dados.md`](docs/padrao_dados.md). Cada linha guarda `fonte_arquivo` + `linha_origem` até o arquivo bruto.

## 3. Verificações de qualidade

**14 de 14** problemas inseridos de propósito foram encontrados ([gabarito](docs/gabarito_dados_simulados.md) × [`relatorio_inconsistencias.csv`](data/processed/relatorio_inconsistencias.csv)):

| Regra | Encontrado | Tratamento |
|---|---|---|
| Q1 negativo | combustível VEI-001 · IPVA VEI-007 | sinal corrigido · descartado (já havia IPVA válido) |
| Q2 vazio | `id_veiculo` vazio · OS sem valor | id **recuperado pelo odômetro** (VEI-001) · descartado |
| Q3 duplicado | combustível · OS · multa | mantida a 1ª ocorrência |
| Q4 inexistente | VEI-099 · placa ZZZ9Z99 | descartado e listado para o gestor |
| Q5 litros > tanque | 980 L em tanque de 55 L | litros = mediana do veículo, valor recalculado |
| Q6 odômetro regrediu | VEI-003 | custo mantido, odômetro ignorado no km |
| Q7 data inválida | `2026-13-05` | descartado |
| Q8 categoria fora do padrão | `"corretiva "` | padronizado |
| Q9 valor zero | OS de R$ 0,00 | sinalizado |

Resultado: 5.201 ok · 4 corrigidos · 2 sinalizados · 8 descartados.

## 4. Benchmark de custos

Grupos de comparação = **porte + uso**. Referência = **mediana** (não é puxada por um veículo muito ruim). Tabela completa (média, mediana, quartis, mín., máx. de todos os indicadores): [`benchmark_grupos.csv`](data/processed/benchmark_grupos.csv).

| Grupo | Veículos | Mediana R$/km | Q1–Q3 R$/km | Mediana km/l |
|---|---|---|---|---|
| Leve urbano | 12 | 0,84 | 0,74 – 0,91 | 10,49 |
| Médio misto | 10 | 1,26 | 1,14 – 1,36 | 6,78 |
| Pesado rodoviário | 8 | 2,93 | 2,87 – 3,02 | 2,60 |

**Custo total da frota (mai–out/2026): R$ 2,23 milhões**: combustível 73,5% · manutenção 15,8% · pedágio 7,7% · impostos 2,5% · multas 0,5%.

![Consumo](docs/img/01_boxplot_consumo.png)
![Participação](docs/img/03_participacao_categorias.png)

## 5. Gap de eficiência

`gap_abs = indicador − mediana do grupo` · `gap_% = gap_abs ÷ mediana`. Para km/l o sinal é invertido (menos km/l = pior). O **excesso em R$** é quanto o veículo gastou acima do que gastaria na mediana do grupo (base para a economia da Sprint 3).

| # | Veículo | Grupo | R$/km | Gap custo/km | Gap consumo | Maior categoria |
|---|---|---|---|---|---|---|
| 1 | VEI-026 | Pesado | 4,73 | **+61%** | 20% pior | manutenção (excesso R$ 80 mil) |
| 2 | VEI-015 | Médio | 1,91 | **+52%** | — | manutenção (R$ 22 mil) |
| 3 | VEI-009 | Leve | 1,02 | +22% | — | multas (17 no período) |
| 4 | VEI-004 | Leve | 1,00 | +20% | **29% pior** | combustível |
| 5 | VEI-007 | Leve | 0,99 | +19% | — | manutenção |

Rankings completos: [por veículo](data/processed/ranking_gap_veiculos.csv) · [por veículo × categoria](data/processed/ranking_gap_categorias.csv). Destaques que o custo total esconde: **VEI-019** gasta 4× a mediana de pedágio (rota?) e **VEI-017** consome 15% mais, mas seu custo/km total ainda parece normal.

![Ranking](docs/img/02_ranking_gap_custo_km.png)

**Correlação simples (veículo-mês):** no grupo médio, o custo/km tem correlação 0,97 com manutenção/km e 0,80 com a quantidade de corretivas; com km rodado, ≈ 0. Ou seja, as diferenças entre veículos parecidos vêm de **manutenção e consumo**, não de rodar mais.

## 6. Diagnóstico por regras

| Nível | Regra | Justificativa |
|---|---|---|
| Eficiente | pior gap (custo/km ou consumo) ≤ 10% | cabe na variação normal de rota, posto e clima |
| Atenção | 10% < gap ≤ 25%, **ou** uma categoria > 2× a mediana pesando ≥ 5% do custo | já é dinheiro relevante ou há uma categoria fora da curva |
| Ineficiente | gap > 25% | um quarto acima da referência não se explica por variação normal |

Resultado: **3 Ineficientes** (VEI-026, VEI-015, VEI-004) · **8 Atenção** (VEI-009, 007, 021, 016, 006, 019, 011, 017) · 19 Eficientes. **As 6 ineficiências plantadas foram todas detectadas**, cada uma com o motivo escrito (ex.: "custo/km +61% vs grupo; consumo 20% pior; manutenção +355%").

## 7. Modelo supervisionado introdutório

| Item | Escolha |
|---|---|
| Algoritmo | Árvore de Decisão (`max_depth=3`), legível como regras |
| Unidade | veículo-mês (30 × 6 = 180 registros) |
| Rótulo | **1 = ineficiente** se o custo/km do mês ficou > 10% acima da mediana do grupo no mesmo mês |
| Atributos | consumo, manutenção/km, pedágio/km, multas/km e km **relativos ao grupo**, nº de corretivas, nº de multas. O custo/km total **não** entra (seria entregar a resposta) |
| Treino / teste | **temporal**: treina em mai–ago (120), testa em set–out (60) |

| Métrica (teste) | Valor |
|---|---|
| Acurácia da árvore | **91,7%** (55 de 60) |
| Baseline (sempre "eficiente") | 66,7% |
| MLP (Ir Além) | 90,0% |

![Matriz](docs/img/04_matriz_confusao.png)

A árvore aprendeu: *manutenção/km bem acima do grupo → ineficiente; senão, consumo mais de 15% pior → ineficiente; senão, multas/km acima do grupo → ineficiente*. Os erros são interpretáveis: VEI-019 em set (pedágio alto, padrão que a árvore não aprendeu com tão poucos exemplos no treino), VEI-017 em set (consumo 15,1% pior, logo abaixo do corte de 15,4%), VEI-002 e VEI-009 em out (multas abaixo do corte aprendido) e VEI-020 em out (manutenção alta no mês, mas o custo total ficou dentro dos 10%). A MLP não superou a árvore e não mostra *por que* decidiu; para o gestor, a árvore é a melhor escolha.

## 8. Regras × modelo

| Regras \ Modelo | Eficiente | Atenção | Ineficiente |
|---|---|---|---|
| **Eficiente** | 11 | 8 | 0 |
| **Atenção** | 4 | 4 | 0 |
| **Ineficiente** | 0 | 1 | 2 |

- **Coincidem** nos casos mais graves: VEI-026 e VEI-004 são *Ineficiente* nos dois; nenhum veículo que as regras acham eficiente é visto como ineficiente pelo modelo.
- **Modelo mais alarmista (8 casos):** ele olha **mês a mês**, então uma revisão preventiva cara num mês vira alerta. As regras olham o semestre, onde isso se dilui. Isso é ruído do modelo, não um problema real.
- **Regras mais sensíveis (4 casos):** VEI-019 (pedágio) e VEI-017 (consumo 15% pior) são pegos pelas regras, mas o modelo não aprendeu esses padrões com tão poucos exemplos; VEI-006 e VEI-011 acumulam manutenção ao longo do semestre, sem um mês isolado muito ruim.
- **Conclusão:** as regras são o diagnóstico oficial (explicáveis e estáveis); o modelo serve como **segunda opinião mensal** para alertas antecipados.

Arquivos: [`comparacao_regras_modelo.csv`](data/processed/comparacao_regras_modelo.csv) · [`diagnostico_final.csv`](data/processed/diagnostico_final.csv)

## 9. Organização e rastreabilidade

- `data/raw/` é a cópia original e nunca é editada; [`log_processamento.csv`](data/processed/log_processamento.csv) registra arquivo, formato, linhas e hash MD5 de cada execução.
- Cada lançamento padronizado aponta para `fonte_arquivo` + `linha_origem`; cada correção fica em `status_qualidade` + `motivo_qualidade`.
- Somente dados fictícios (placas aleatórias, sem motoristas, sem dados de clientes); nenhuma senha no repositório (`.gitignore` cobre `.env`).
- O que ainda é **simulado**: as fontes de custo, as leituras do ESP32 (potenciômetros) e o CSV de telemetria de exemplo.

---

## 🗓️ Planejamento

Kanban (Trello): `[link do quadro]` · Cartões prontos para copiar: [`docs/kanban.md`](docs/kanban.md)

| Sprint | Entrega | Status |
|---|---|---|
| 1 | Base: usuários, User Stories, padrão de dados, dados simulados, arquitetura | ✅ (enxuta) |
| 2 | Ingestão, qualidade, benchmark, gap, regras, modelo, ESP32 | ✅ |
| 3 | Economia em R$, recomendações ligadas ao portfólio, relatório gestor/CFO | ⏳ |

**Pendente antes da entrega da Sprint 2:** captura real do Monitor Serial, print e link do Wokwi, vídeo, nomes do grupo.

**Responsáveis pela Sprint 3:** `[preencher em docs/kanban.md]`

---

## 📁 Estrutura de pastas

```
ENTERPRISE CHALLENGE/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/              # entradas simuladas (cópia original, nunca editada)
│   ├── telemetria/       # CSV do Monitor Serial do ESP32
│   └── processed/        # saídas do pipeline (base padronizada, relatórios, rankings, diagnóstico)
├── docs/
│   ├── padrao_dados.md            # campos, regras de qualidade, indicadores
│   ├── arquitetura.md             # módulos, fluxo, o que é funcional x simulado
│   ├── gabarito_dados_simulados.md
│   ├── esp32_wokwi.md             # montagem, limites e roteiro de teste do ESP32
│   ├── kanban.md
│   └── img/                       # gráficos gerados + print do circuito
└── src/
    ├── main.py                    # roda o pipeline completo
    ├── sprint2_demo.ipynb         # demonstração passo a passo (vídeo)
    ├── config.py                  # caminhos e limites
    ├── gerar_dados_simulados.py   # DADOS
    ├── ingestao.py                # DADOS
    ├── telemetria.py              # DADOS
    ├── normalizacao.py            # PROCESSAMENTO
    ├── qualidade.py               # PROCESSAMENTO
    ├── indicadores.py             # ANÁLISE
    ├── benchmark.py               # ANÁLISE
    ├── diagnostico_regras.py      # DIAGNÓSTICO
    ├── modelo_eficiencia.py       # DIAGNÓSTICO
    ├── graficos.py
    └── esp32/
        ├── sketch.ino
        └── diagram.json
```

## 🔧 Como executar o código

Pré-requisitos: Python 3.10+ e as bibliotecas de `requirements.txt` (pandas, numpy, scikit-learn, matplotlib). Funciona localmente ou no Google Colab.

```bash
pip install -r requirements.txt
python src/gerar_dados_simulados.py   # (opcional) recria data/raw/ — semente fixa, sempre igual
python src/main.py                    # pipeline completo: imprime cada etapa e grava data/processed/ e docs/img/
jupyter notebook src/sprint2_demo.ipynb   # demonstração célula a célula
```

**Exemplo de saída** (`python src/main.py`, trecho):

```
2. INCONSISTENCIAS ENCONTRADAS
   Q5 combustivel.csv  82  VEI-002  980 L > tanque de 55 L  Corrigido: litros = mediana do veiculo (39.1 L)
   ...
Total: 14 | ok: 5201 | descartado: 8 | corrigido: 4 | sinalizado: 2

6. DIAGNOSTICO POR REGRAS
   VEI-026  PESADO_RODOVIARIO  Ineficiente  custo/km +61% vs grupo; consumo 20% pior; manutenção +355%
7. MODELO SUPERVISIONADO (Arvore de Decisao)
Acuracia arvore: 91.7% | baseline: 66.7% | MLP (Ir Alem): 90.0%
```

ESP32: ver [`docs/esp32_wokwi.md`](docs/esp32_wokwi.md).

## 📎 Links

- Vídeo da Sprint 2: `[link YouTube não listado]`
- Projeto Wokwi: `[link do Wokwi]`
- Kanban: `[link do Trello]`

## 🗃 Histórico de lançamentos

* 0.2.0 - `[data da entrega]`
    * Sprint 2: pipeline funcional (ingestão, normalização, qualidade, indicadores, benchmark, gap, diagnóstico por regras, árvore de decisão + MLP), ESP32 no Wokwi com detecção de anomalias, gráficos e notebook de demonstração.
* 0.1.0 - 14/11/2026
    * Sprint 1 (base): User Stories, padrão de dados, dados simulados com erros plantados, arquitetura e planejamento.

---

## 📋 Licença

<img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/cc.svg?ref=chooser-v1"><img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/by.svg?ref=chooser-v1"><p xmlns:cc="http://creativecommons.org/ns#" xmlns:dct="http://purl.org/dc/terms/"><a property="dct:title" rel="cc:attributionURL" href="https://github.com/SabrinaOtoni/TEMPLATE-FIAP-GRAD-ON-IA">MODELO GIT FIAP</a> por <a rel="cc:attributionURL dct:creator" property="cc:attributionName" href="https://fiap.com.br">FIAP</a> está licenciado sobre <a href="http://creativecommons.org/licenses/by/4.0/?ref=chooser-v1" target="_blank" rel="license noopener noreferrer" style="display:inline-block;">Attribution 4.0 International</a>.</p>
