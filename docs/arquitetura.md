# Arquitetura da Solução

## Visão completa (Challenge inteiro)

```mermaid
flowchart LR
    subgraph ENTRADA["1 · Entrada de dados"]
        A1[Planilhas / CSV]
        A2[Extratos TXT]
        A3[JSON de sistemas]
        A4[ESP32 Wokwi<br/>telemetria]
        A5[PDF / imagens / prints<br/><i>Ir Além - OCR/IA</i>]
    end

    subgraph TRAT["2 · Tratamento"]
        B1[Ingestão Python<br/>identifica a fonte]
        B2[Normalização Pandas<br/>categorias, unidades, datas, placa→id]
        B3[Verificações de qualidade<br/>Q1–Q9 + relatório]
    end

    subgraph ANALISE["3 · Análise"]
        C1[Indicadores<br/>R$/km, km/l, % categoria]
        C2[Benchmark por grupo<br/>porte + uso]
        C3[Gap de eficiência<br/>ranking veículo/categoria]
    end

    subgraph DIAG["4 · Diagnóstico"]
        D1[Regras de negócio<br/>eficiente / atenção / ineficiente]
        D2[Modelo supervisionado<br/>introdutório]
    end

    subgraph SAIDA["5 · Sprint 3+"]
        E1[Economia estimada R$]
        E2[Recomendações +<br/>portfólio Sem Parar]
        E3[Relatório gestor / CFO]
    end

    A1 & A2 & A3 & A4 & A5 --> B1 --> B2 --> B3 --> C1 --> C2 --> C3 --> D1 & D2 --> E1 --> E2 --> E3
```

## Módulos (pasta `src/`)

| Módulo | Responsabilidade | Sprint |
|---|---|---|
| Camada | Módulo | Responsabilidade | Status |
|---|---|---|---|
| Dados | `gerar_dados_simulados.py` | Cria as fontes brutas com erros plantados | ✅ funcional (dados simulados) |
| Dados | `ingestao.py` | Lê CSV/TXT/JSON, marca a origem de cada linha e grava `log_processamento.csv` | ✅ funcional |
| Dados | `telemetria.py` | Lê o CSV do Monitor Serial do ESP32 e resume as anomalias | ✅ funcional (exemplo até a captura real) |
| Dados | `esp32/sketch.ino` + `diagram.json` | Leituras no Wokwi + detecção de anomalias | ✅ funcional no simulador |
| Processamento | `normalizacao.py` | Converte tudo para o padrão único (`padrao_dados.md`) | ✅ funcional |
| Processamento | `qualidade.py` | Aplica Q1–Q9 e gera `relatorio_inconsistencias.csv` | ✅ funcional |
| Análise | `indicadores.py` | km, km/l, R$/km, participação % (veículo-mês e veículo) | ✅ funcional |
| Análise | `benchmark.py` | Estatísticas por grupo, gap, rankings e correlação | ✅ funcional |
| Diagnóstico | `diagnostico_regras.py` | Classificação Eficiente / Atenção / Ineficiente | ✅ funcional |
| Diagnóstico | `modelo_eficiencia.py` | Árvore de decisão + avaliação + MLP (Ir Além) | ✅ funcional |
| Apresentação | `graficos.py` · `main.py` · `sprint2_demo.ipynb` | Gráficos, orquestração e demonstração | ✅ funcional |
| — | `economia.py` · `recomendacoes.py` | Economia em R$ e plano de ação | ⏳ Sprint 3 |

**O que ainda é simulado:** todas as fontes de custo (fictícias), as leituras do ESP32 (potenciômetros no Wokwi) e o arquivo de telemetria de exemplo, até ser substituído pela captura real do Monitor Serial.

## Fluxo de pastas de dados

```
data/raw/        → arquivos de entrada originais (NUNCA editados à mão: cópia preservada)
data/telemetria/ → CSV exportado do Monitor Serial do Wokwi
data/processed/  → saídas geradas pelo pipeline:
    log_processamento.csv          arquivos lidos, formato, linhas, hash MD5
    custos_padronizados.csv/.json  base integrada no padrão único
    relatorio_inconsistencias.csv  problema encontrado + tratamento aplicado
    indicadores_veiculo_mes.csv    indicadores por veículo e mês
    indicadores_veiculo.csv        indicadores do período
    benchmark_grupos.csv           média, mediana, quartis por grupo
    gaps_veiculo.csv               gap absoluto e % por indicador e categoria
    ranking_gap_veiculos.csv       ranking por veículo
    ranking_gap_categorias.csv     ranking veículo × categoria (excesso em R$)
    base_modelo.csv                atributos + rótulo do modelo
    previsoes_teste.csv            previsões do modelo no teste
    comparacao_regras_modelo.csv   regras × modelo por veículo
    resumo_telemetria.csv          anomalias por veículo
    diagnostico_final.csv          tudo junto por veículo
```

## Dados incompletos (proposta)

O diagnóstico informa um **nível de confiança** conforme as categorias disponíveis por veículo:

| Nível | Dados presentes | O que a ferramenta faz |
|---|---|---|
| Alto | Combustível com odômetro + ≥ 3 outras categorias | Diagnóstico completo |
| Médio | Combustível com odômetro + 1–2 categorias | Diagnóstico parcial + lista do que falta |
| Baixo | Sem odômetro | Usa km médio do grupo como estimativa e pede o odômetro |

## Segurança e cuidados com dados

- Somente dados fictícios; placas aleatórias; nenhum dado pessoal de motorista.
- Nenhuma senha ou chave no repositório (`.gitignore` para `.env`).
- `data/raw/` preservado como cópia original para rastreabilidade.
- Repositório privado, compartilhado só com `fiap-tutoria` e o grupo.
