"""Configuracoes centrais: caminhos, categorias e limites usados no pipeline."""
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
TELEMETRIA = BASE / "data" / "telemetria"
PROCESSED = BASE / "data" / "processed"
IMG = BASE / "docs" / "img"

for p in (PROCESSED, IMG, TELEMETRIA):
    p.mkdir(parents=True, exist_ok=True)

PERIODO_INICIO = "2026-05-01"
PERIODO_FIM = "2026-10-31"

CATEGORIAS = ["combustivel", "manutencao", "pedagio", "multas", "impostos", "outros"]

# Dicionario de sinonimos para unificar categorias/subcategorias (regra Q8)
SINONIMOS_TIPO_MANUTENCAO = {
    "preventiva": "preventiva", "prev": "preventiva", "revisao": "preventiva",
    "corretiva": "corretiva", "corr": "corretiva", "reparo": "corretiva",
}

# --- Limites do diagnostico por regras (gap percentual contra a mediana do grupo) ---
LIMITE_ATENCAO = 0.10        # gap > 10%  -> atencao
LIMITE_INEFICIENTE = 0.25    # gap > 25%  -> ineficiente
LIMITE_CATEGORIA = 1.00      # categoria com custo/km > 2x a mediana do grupo -> no minimo atencao

# --- Rotulo do modelo supervisionado (veiculo-mes) ---
LIMITE_ROTULO = 0.10         # custo/km do mes > 10% acima da mediana do grupo -> ineficiente (1)
MESES_TREINO = ["2026-05", "2026-06", "2026-07", "2026-08"]
MESES_TESTE = ["2026-09", "2026-10"]

# Paleta (referencia validada do skill de dataviz): grupos = categoricas, niveis = status
COR_GRUPO = {"LEVE_URBANO": "#2a78d6", "MEDIO_MISTO": "#eb6834", "PESADO_RODOVIARIO": "#1baf7a"}
COR_NIVEL = {"Eficiente": "#0ca30c", "Atenção": "#fab219", "Ineficiente": "#d03b3b"}
COR_TEXTO = "#0b0b0b"
COR_TEXTO_2 = "#52514e"
COR_GRADE = "#e4e3df"
COR_FUNDO = "#fcfcfb"
