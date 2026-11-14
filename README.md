# FIAP - Faculdade de Informática e Administração Paulista

<p align="center">
<a href="https://www.fiap.com.br/">
  <img src="/assets/logo-fiap.png"
       alt="FIAP - Faculdade de Informática e Administração Paulista"
       width="40%">
</a>
</p>

<br>

# ENTERPRISE CHALLENGE - SEM PARAR EMPRESAS
## Calculadora de Redução de Custos de Frota

## Integrantes do Grupo:
- <a href="https://www.linkedin.com/in/raiane-sirlene-silva/">Raiane Sirlene da Silva</a> — RM 575984
- `Rodrigo Textor de Textor` — RM `574243`
- `Pedro Victor Pires` — RM `575181`

---

## Descrição

O gestor de frota recebe os custos da operação espalhados: abastecimento numa planilha, pedágio no extrato da tag, manutenção no sistema da oficina, multas em relatórios e impostos no financeiro. Ele tem os dados, mas não consegue responder rápido a duas perguntas: **quanto a minha operação realmente custa** e **onde ela está menos eficiente do que deveria**.

A **Calculadora de Redução de Custos de Frota** recebe esses arquivos em formatos diferentes, padroniza tudo em uma base única, calcula indicadores (custo por km, consumo em km/l, peso de cada categoria), compara cada veículo com **veículos semelhantes** (benchmark justo por porte e tipo de uso) e aponta as ineficiências. Nas próximas etapas, o diagnóstico vira **economia estimada em R$** e **recomendações**, ligadas às soluções da Sem Parar Empresas quando fizer sentido (Multiabastece, Tag, Gestor de Multas, Gestão de Manutenção).

> **Sobre a Sprint 1:** esta entrega foi feita de forma enxuta, cobrindo apenas a base que a Sprint 2 precisa: usuários e User Stories, padrão de dados, massa de dados simulada, arquitetura e planejamento.

---

## Usuários e necessidades

| Perfil | Necessidade principal | O que a solução entrega |
|---|---|---|
| **Gestor de Frota** | Saber onde está perdendo dinheiro, veículo por veículo | Ranking de gaps por veículo e por categoria, alertas de anomalia |
| **CFO / Liderança** | Visão do custo total e do impacto financeiro | Custo total consolidado, R$/km por grupo, economia potencial (Sprint 3) |
| **Sem Parar Empresas** | Gerar leads qualificados e melhorar benchmarks | Oportunidades ligadas ao portfólio; base de benchmarks que melhora com o uso |

## User Stories selecionadas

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

## Dados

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

## Proposta de diagnóstico

1. **Consolidar:** todos os custos viram linhas no mesmo padrão, com origem rastreável.
2. **Medir:** R$/km, km/l e % por categoria, por veículo e por mês.
3. **Comparar:** cada veículo contra a **mediana do seu grupo** (nunca leve contra pesado).
4. **Classificar:** por regras de gap (*eficiente / atenção / ineficiente*) e por um modelo supervisionado introdutório; depois, comparar os dois.
5. **Orientar:** quando faltar dado, informar o nível de confiança e o que precisa ser enviado.

## Arquitetura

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

## Planejamento


| Sprint | Entrega | Status |
|---|---|---|
| 1 | Base: usuários, User Stories, padrão de dados, dados simulados, arquitetura | ✅ (enxuta) |
| 2 | Ingestão, qualidade, benchmark, gap, regras, modelo, ESP32 | 🔄 |
| 3 | Economia em R$, recomendações, relatório gestor/CFO | ⏳ |

### Divisão da Sprint 2

| Frente | Responsável |
|---|---|
| ESP32/Wokwi: telemetria + anomalias + CSV exportado | `[Rodrigo Textor]` |
| Ingestão + normalização (Python/Pandas) | `[Pedro Victor Pires]` |
| Verificações de qualidade + relatório de inconsistências | `[Raiane Sirlene/Pedro Victor]` |
| Benchmark, gap e ranking (estatística + gráficos) | `[Raiane Sirlene ]` |
| Regras de diagnóstico + modelo supervisionado + comparação | `[ Raiane Sirlene, Rodrigo Textor]` |
| README, repositório, diagrama, Kanban e vídeo | `[Raiane Sirlene]` |

---

## Estrutura de pastas

```
/
├── README.md
├── assets/
│   └── logo-fiap.png
├── data/
│   └── raw/            # arquivos de entrada simulados (cópia original preservada)
├── docs/
│   ├── padrao_dados.md
│   ├── arquitetura.md
│   └── gabarito_dados_simulados.md
└── src/
    └── gerar_dados_simulados.py
```

## Como executar o código

Pré-requisito: Python 3.10+ (só biblioteca padrão para gerar os dados; Pandas na Sprint 2).

```bash
python src/gerar_dados_simulados.py
```

Os arquivos são recriados em `data/raw/`. A semente é fixa, então o resultado é sempre o mesmo.

## Links

- Vídeo da Sprint 2: `[link YouTube não listado]`

## 🗃 Histórico de lançamentos

* 0.1.0 - 14/11/2026
    * Sprint 1 (base): User Stories, padrão de dados, dados simulados com erros plantados, arquitetura e planejamento.

---

## Licença

<img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/cc.svg?ref=chooser-v1"><img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/by.svg?ref=chooser-v1"><p xmlns:cc="http://creativecommons.org/ns#" xmlns:dct="http://purl.org/dc/terms/"><a property="dct:title" rel="cc:attributionURL" href="https://github.com/SabrinaOtoni/TEMPLATE-FIAP-GRAD-ON-IA">MODELO GIT FIAP</a> por <a rel="cc:attributionURL dct:creator" property="cc:attributionName" href="https://fiap.com.br">FIAP</a> está licenciado sobre <a href="http://creativecommons.org/licenses/by/4.0/?ref=chooser-v1" target="_blank" rel="license noopener noreferrer" style="display:inline-block;">Attribution 4.0 International</a>.</p>
