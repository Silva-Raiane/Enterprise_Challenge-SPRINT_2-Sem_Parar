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
| `gerar_dados_simulados.py` | Cria as fontes brutas com erros plantados | 1 ✅ |
| `ingestao.py` | Lê CSV/TXT/JSON, registra quais arquivos foram processados | 2 |
| `normalizacao.py` | Converte tudo para o padrão único (`padrao_dados.md`) | 2 |
| `qualidade.py` | Aplica Q1–Q9 e gera `relatorio_inconsistencias.csv` | 2 |
| `indicadores.py` | km, km/l, R$/km, participação % | 2 |
| `benchmark.py` | Estatísticas por grupo, gap e ranking | 2 |
| `diagnostico_regras.py` | Classificação por limites de gap | 2 |
| `modelo_eficiencia.py` | Classificação supervisionada + avaliação | 2 |
| `esp32/` (Wokwi) | Leituras + detecção de anomalias | 2 |
| `economia.py` · `recomendacoes.py` | Economia em R$ e plano de ação | 3 |

## Fluxo de pastas de dados

```
data/raw/        → arquivos de entrada originais (NUNCA editados à mão: cópia preservada)
data/processed/  → custos_padronizados.csv, indicadores, benchmark, diagnóstico
data/telemetria/ → CSV exportado do Monitor Serial do Wokwi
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
