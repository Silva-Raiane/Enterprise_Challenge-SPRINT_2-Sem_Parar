# Gabarito dos Dados Simulados

Os arquivos de `data/raw/` foram gerados por `src/gerar_dados_simulados.py` (semente fixa `2026`, sempre gera os mesmos dados). Abaixo está **o que foi inserido de propósito**. Na Sprint 2, o pipeline deve encontrar tudo isso sozinho; este gabarito serve para conferir se encontrou.

## 1. Inconsistências inseridas (verificações de qualidade)

| ID | Arquivo | Onde | Problema | Regra (padrao_dados.md) |
|---|---|---|---|---|
| C1 | combustivel.csv | VEI-001, 2026-06-11, odômetro 129636 | Linha duplicada | Q3 |
| C2 | combustivel.csv | VEI-001, 2026-08-30 | `valor_total` negativo (−229,72) | Q1 |
| C3 | combustivel.csv | 2026-10-28, odômetro 141752 | `id_veiculo` vazio | Q2 |
| C4 | combustivel.csv | 2026-07-11, Posto Itaúna Sul | Veículo `VEI-099` não existe | Q4 |
| C5 | combustivel.csv | VEI-002, 2026-10-20 | 980 L num tanque de 55 L | Q5 |
| C6 | combustivel.csv | VEI-003, 2026-09-28 | Odômetro volta 1.500 km | Q6 |
| C7 | combustivel.csv | VEI-004, data `2026-13-05` | Data inválida (mês 13) | Q7 |
| M1 | manutencao.json | OS-00006 (VEI-005) | `valor` vazio (null) | Q2 |
| M2 | manutencao.json | OS-00013 (VEI-007) | OS duplicada | Q3 |
| M3 | manutencao.json | OS-00021 (VEI-013) | Tipo `"corretiva "` fora do padrão | Q8 |
| M4 | manutencao.json | OS-00031 (VEI-015) | Valor 0,00 | Q9 |
| P1 | pedagio.txt | 03/05/2026, BR-040 | Placa `ZZZ9Z99` não cadastrada | Q4 |
| MU1 | multas.csv | ZSR7Y97, 02/10/2026 | Multa duplicada | Q3 |
| I1 | impostos.json | VEI-007, IPVA | Valor anual negativo (−1.200,00) | Q1 |

## 2. Ineficiências inseridas (o diagnóstico deve apontar)

| Veículo | Grupo | Ineficiência | Evidência esperada |
|---|---|---|---|
| VEI-004 | LEVE_URBANO | Consumo 30% pior | ~7,2 km/l vs mediana ~10,3 |
| VEI-009 | LEVE_URBANO | Multas excessivas | ~17 multas no período vs 0–2 dos demais |
| VEI-015 | MEDIO_MISTO | Manutenção corretiva excessiva | 6 corretivas (~R$ 25 mil) vs ~R$ 9 mil do 2º pior do grupo |
| VEI-017 | MEDIO_MISTO | Consumo 15% pior | ~5,6 km/l vs mediana ~6,6 |
| VEI-019 | MEDIO_MISTO | Pedágio fora do padrão do grupo | ~340 passagens vs ~90 do 2º colocado (rota ruim?) |
| VEI-026 | PESADO_RODOVIARIO | Consumo 20% pior **e** manutenção excessiva | ~2,1 km/l vs ~2,56 · corretivas ~R$ 91 mil · deve ser o pior do grupo |

Sugestão para a telemetria do ESP32: simular o **VEI-026** com RPM alto e o **VEI-004** com marcha lenta excessiva, assim a anomalia do sensor "explica" o consumo ruim no diagnóstico.
