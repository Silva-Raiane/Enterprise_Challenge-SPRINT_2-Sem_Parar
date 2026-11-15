# Padrão de Dados — Calculadora de Redução de Custos de Frota

Este documento define **o que entra**, **o padrão único para o qual tudo será convertido** e **os indicadores** que serão calculados. Ele serve de contrato entre a ingestão (Python), o benchmark (Estatística) e o diagnóstico (Regras + ML) da Sprint 2.

> Todos os dados são **fictícios/simulados**. Não há dados reais de clientes da Sem Parar Empresas.

---

## 1. Fontes de entrada (`data/raw/`)

Cada fonte imita um sistema diferente do gestor, com formato, separador, data e chave de identificação **propositalmente diferentes**.

| Arquivo | Origem simulada | Formato | Chave do veículo | Particularidades |
|---|---|---|---|---|
| `cadastro_frota.csv` | Sistema interno da frota | CSV `,` | `id_veiculo` | Tabela-mestre: define o grupo de benchmark |
| `combustivel.csv` | Extrato de abastecimento (tipo Multiabastece) | CSV `,`, ponto decimal, data ISO | `id_veiculo` | Traz odômetro → base do cálculo de km |
| `manutencao.json` | Sistema de oficinas | JSON aninhado (`ordens_servico`) | `veiculo` | Data `dd/mm/aaaa`; tipo Preventiva/Corretiva |
| `pedagio.txt` | Extrato da tag (tipo Tag Sem Parar) | Texto `;` com cabeçalho/rodapé | `placa` | Valor como `R$ 12,40` |
| `multas.csv` | Relatório de infrações (tipo Gestor de Multas) | CSV `;`, vírgula decimal | `placa` | Colunas com nomes e acentos diferentes |
| `impostos.json` | Planilha do financeiro | JSON lista | `id_veiculo` | Valor **anual** → rateado por mês |
| `telemetria_esp32.csv` *(Sprint 2)* | ESP32 simulado no Wokwi | CSV | `id_veiculo` | Leituras periódicas + flag de anomalia |

Período simulado: **mai/2026 a out/2026 (6 meses)** · 30 veículos em 3 perfis.

---

## 2. Cadastro da frota (dimensão)

| Campo | Tipo | Descrição |
|---|---|---|
| `id_veiculo` | texto `VEI-000` | Identificador único (chave comum de todos os arquivos) |
| `placa` | texto | Placa Mercosul fictícia (usada para ligar pedágio e multas) |
| `modelo` | texto | Modelo do veículo |
| `tipo` | texto | Utilitário leve, Caminhão 3/4 (VUC), Cavalo mecânico |
| `porte` | Leve / Medio / Pesado | Porte |
| `perfil_uso` | Urbano / Misto / Rodoviario | Tipo de operação predominante |
| `grupo_benchmark` | texto | `porte + uso` → grupo de comparação justa |
| `combustivel` | texto | Gasolina / Diesel S10 |
| `ano_fabricacao` | inteiro | Ano |
| `capacidade_tanque_l` | número (L) | Usado para validar abastecimentos impossíveis |
| `km_inicial` | número (km) | Odômetro no início do período |

### Grupos de benchmark

| Grupo | Qtd | Por que separar |
|---|---|---|
| `LEVE_URBANO` | 12 | Entregas urbanas, baixo km, quase sem pedágio, ~10 km/l |
| `MEDIO_MISTO` | 10 | Cidade + estrada, pedágio moderado, ~6–7 km/l |
| `PESADO_RODOVIARIO` | 8 | Alto km, pedágio alto por eixo, ~2,5 km/l |

Um caminhão pesado nunca é comparado a um utilitário urbano: cada veículo é medido **contra a mediana do seu grupo**.

---

## 3. Padrão único de custos (`data/processed/custos_padronizados.csv`) — saída da Sprint 2

Todas as fontes de custo viram **uma linha por lançamento** neste formato:

| Campo | Tipo | Regra de padronização |
|---|---|---|
| `id_registro` | texto | `<fonte>-<nº da linha>` (rastreabilidade até o arquivo bruto) |
| `id_veiculo` | texto | Placa → `id_veiculo` via cadastro |
| `data` | data ISO `AAAA-MM-DD` | Converter `dd/mm/aaaa` |
| `periodo` | texto `AAAA-MM` | Derivado da data |
| `categoria` | `combustivel` · `manutencao` · `pedagio` · `multas` · `impostos` · `outros` | Minúsculo, sem acento |
| `subcategoria` | texto | Ex.: preventiva/corretiva, IPVA/licenciamento, código da infração |
| `valor_brl` | decimal (ponto) | Remover `R$`, trocar vírgula por ponto |
| `quantidade` | decimal | Litros (combustível); 1 nos demais |
| `unidade` | `L` · `un` | Unidade da quantidade |
| `odometro_km` | inteiro | Só combustível |
| `fonte_arquivo` | texto | Nome do arquivo de origem |
| `status_qualidade` | `ok` · `corrigido` · `sinalizado` · `descartado` | Resultado das verificações |
| `motivo_qualidade` | texto | Regra que gerou o status |

**Regra de rateio de impostos:** `valor_anual / 12` lançado em cada mês do período.

---

## 4. Verificações de qualidade (aplicadas na Sprint 2)

| Código | Verificação | Tratamento planejado |
|---|---|---|
| Q1 | Valor negativo indevido | Combustível: **corrigido** (sinal invertido; litros × preço confirmam o valor). Impostos: **descartado** se já existe lançamento positivo do mesmo tributo |
| Q2 | Campo obrigatório vazio (`id_veiculo`, `valor`, `data`) | `id_veiculo` de combustível: **recuperado pelo odômetro** quando só um veículo "encaixa" na sequência; caso contrário, descartado |
| Q3 | Registro duplicado (todas as colunas iguais / mesma OS) | Manter o primeiro, descartar o restante |
| Q4 | Veículo ou placa inexistente no cadastro | Descartado do benchmark e listado para o gestor |
| Q5 | Litros maiores que a capacidade do tanque | **Corrigido**: litros = mediana do veículo, valor = litros × preço do litro |
| Q6 | Odômetro menor que o anterior | Sinalizado: custo e litros mantidos, odômetro ignorado no cálculo de km |
| Q7 | Data inválida ou fora do período | Descartar |
| Q8 | Categoria fora do padrão (caixa, espaços, sinônimos) | Corrigir (`strip().lower()` + dicionário) |
| Q9 | Valor zero em custo | Sinalizar como suspeito |

Toda inconsistência vai para `data/processed/relatorio_inconsistencias.csv`.

---

## 5. Indicadores (por veículo e por mês)

| Indicador | Fórmula | Uso |
|---|---|---|
| `km_rodado` | odômetro máx − odômetro mín (combustível válido) | Base de tudo |
| `consumo_km_l` | km_rodado / litros | Eficiência energética |
| `custo_total` | soma de `valor_brl` | Custo real da operação |
| `custo_por_km` | custo_total / km_rodado | **Indicador principal** do benchmark |
| `custo_categoria_por_km` | custo da categoria / km_rodado | Gap por categoria |
| `participacao_categoria_%` | custo da categoria / custo_total | Peso de cada despesa |
| `qtd_multas` · `qtd_corretivas` | contagem | Atributos do modelo |

**Benchmark do grupo:** média, mediana e quartis (Q1, Q3) de cada indicador dentro do `grupo_benchmark`. A **mediana** é a referência (resiste a valores extremos).

**Gap de eficiência:** `gap_abs = indicador − mediana_grupo` · `gap_% = gap_abs / mediana_grupo`.

---

## 6. Telemetria (ESP32 / Wokwi) — formato esperado

| Campo | Exemplo | Limite de anomalia (proposta) |
|---|---|---|
| `timestamp` | 2026-10-01T08:00:05 | — |
| `id_veiculo` | VEI-026 | — |
| `velocidade_kmh` | 92 | > 90 (pesado) / > 110 (leve) |
| `rpm` | 2350 | > 2200 (pesado, fora da faixa econômica) |
| `nivel_combustivel_pct` | 38 | queda brusca > 15 p.p. parado = suspeita |
| `temperatura_motor_c` | 104 | > 105 °C |
| `anomalia` | 1 | 0/1 |
| `tipo_anomalia` | RPM_ALTO | texto |
