"""
CMA - Centro Inteligente de Monitoramento de Ativos Rodoviarios
Sprint 1 - Prova de conceito dos indicadores e regras (dados SIMULADOS)

O que este script faz:
  1. Monta um cadastro simulado de 8 equipamentos (CFTV, PMV, SAT, SCA, Callbox)
  2. Calcula o Indice de Saude (IS, 0 a 100) de cada equipamento
  3. Classifica em Normal / Atencao / Critico
  4. Calcula a criticidade operacional (1 a 5) e o risco (0 a 100)
  5. Ajusta uma regressao linear simples no historico do IS (tendencia)
  6. Recomenda a acao: Monitorar / Inspecionar / Programar manutencao / Priorizar atendimento
  7. Demonstra busca binaria, ordenacao e fila de prioridade
  8. Gera os CSVs em data/ e os graficos em docs/img/

Execucao:  python src/cma_sprint1.py   (requer numpy e matplotlib)
"""

import csv
import heapq
import math
import os
import random
from datetime import date, timedelta

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR_DADOS = os.path.join(RAIZ, "data")
DIR_IMG = os.path.join(RAIZ, "docs", "img")
HOJE = date(2026, 11, 25)
random.seed(42)

# --------------------------------------------------------------------------
# 1. CADASTRO SIMULADO
# --------------------------------------------------------------------------
# Campos de condicao (janela movel de 30 dias):
#   disponibilidade_30d : % do tempo em que o equipamento respondeu ao CCO
#   alarmes_leves/medios/graves : contagem de alarmes nos ultimos 30 dias
#   alarme_grave_ativo  : existe alarme grave aberto agora?
#   indicador_tecnico   : medida propria de cada tipo (ver normalizar_tecnico)
#   dias_desde_preventiva / intervalo_preventiva_dias : situacao do plano
EQUIPAMENTOS = [
    dict(id="CFTV-0412", tipo="CFTV", descricao="Camera PTZ - serra", rodovia="RD-101", km=41.2,
         sentido="Norte", lat=-23.32, lon=-46.58, instalacao="2021-03-10", vida_util_anos=8,
         estado="Operando", trecho_critico=True, redundante=False,
         disponibilidade_30d=99.1, alarmes_leves=2, alarmes_medios=0, alarmes_graves=0,
         alarme_grave_ativo=False, indicador_tecnico=0.8,  # perda de pacotes (%)
         dias_desde_preventiva=60, intervalo_preventiva_dias=90),
    dict(id="PMV-0087", tipo="PMV", descricao="Painel fixo - aproximacao pedagio", rodovia="RD-101", km=58.0,
         sentido="Sul", lat=-23.18, lon=-46.70, instalacao="2017-08-22", vida_util_anos=10,
         estado="Operando", trecho_critico=False, redundante=False,
         disponibilidade_30d=93.5, alarmes_leves=6, alarmes_medios=4, alarmes_graves=0,
         alarme_grave_ativo=False, indicador_tecnico=95.5,  # pixels funcionais (%)
         dias_desde_preventiva=150, intervalo_preventiva_dias=120),
    dict(id="SAT-0215", tipo="SAT", descricao="Laco indutivo - 3 faixas", rodovia="RD-202", km=12.5,
         sentido="Leste", lat=-23.48, lon=-46.40, instalacao="2015-05-04", vida_util_anos=10,
         estado="Falha", trecho_critico=False, redundante=False,
         disponibilidade_30d=61.0, alarmes_leves=3, alarmes_medios=5, alarmes_graves=3,
         alarme_grave_ativo=True, indicador_tecnico=38.0,  # completude dos registros (%)
         dias_desde_preventiva=200, intervalo_preventiva_dias=180),
    dict(id="SCA-0031", tipo="SCA", descricao="Estacao meteorologica com visibilimetro", rodovia="RD-101", km=66.8,
         sentido="Ambos", lat=-23.09, lon=-46.78, instalacao="2020-11-15", vida_util_anos=10,
         estado="Operando", trecho_critico=True, redundante=False,
         disponibilidade_30d=97.0, alarmes_leves=4, alarmes_medios=2, alarmes_graves=0,
         alarme_grave_ativo=False, indicador_tecnico=88.0,  # sensores integros / completude (%)
         dias_desde_preventiva=95, intervalo_preventiva_dias=90),
    dict(id="CBX-1103", tipo="Callbox", descricao="Telefone de emergencia", rodovia="RD-202", km=23.0,
         sentido="Leste", lat=-23.44, lon=-46.31, instalacao="2022-02-01", vida_util_anos=10,
         estado="Operando", trecho_critico=False, redundante=True,
         disponibilidade_30d=99.6, alarmes_leves=1, alarmes_medios=0, alarmes_graves=0,
         alarme_grave_ativo=False, indicador_tecnico=12.7,  # tensao da bateria (V)
         dias_desde_preventiva=40, intervalo_preventiva_dias=180),
    dict(id="CBX-1121", tipo="Callbox", descricao="Telefone de emergencia - sem sinal celular", rodovia="RD-202", km=31.0,
         sentido="Oeste", lat=-23.41, lon=-46.24, instalacao="2014-06-30", vida_util_anos=10,
         estado="Operando", trecho_critico=True, redundante=False,
         disponibilidade_30d=88.0, alarmes_leves=2, alarmes_medios=3, alarmes_graves=1,
         alarme_grave_ativo=False, indicador_tecnico=11.8,  # tensao da bateria (V)
         dias_desde_preventiva=260, intervalo_preventiva_dias=180),
    dict(id="CFTV-0455", tipo="CFTV", descricao="Camera fixa - trecho urbano", rodovia="RD-202", km=5.0,
         sentido="Oeste", lat=-23.53, lon=-46.47, instalacao="2023-09-12", vida_util_anos=8,
         estado="Operando", trecho_critico=False, redundante=True,
         disponibilidade_30d=98.2, alarmes_leves=18, alarmes_medios=0, alarmes_graves=0,
         alarme_grave_ativo=False, indicador_tecnico=1.5,  # perda de pacotes (%)
         dias_desde_preventiva=30, intervalo_preventiva_dias=90),
    dict(id="PMV-0102", tipo="PMV", descricao="Painel fixo - antes da serra", rodovia="RD-101", km=70.1,
         sentido="Norte", lat=-23.05, lon=-46.82, instalacao="2019-04-18", vida_util_anos=10,
         estado="Operando", trecho_critico=True, redundante=False,
         disponibilidade_30d=98.8, alarmes_leves=2, alarmes_medios=1, alarmes_graves=0,
         alarme_grave_ativo=False, indicador_tecnico=97.0,  # pixels funcionais (%)
         dias_desde_preventiva=70, intervalo_preventiva_dias=120),
]

# Inclinacao "real" usada so para SIMULAR o historico diario do IS (pontos/dia)
TENDENCIA_SIMULADA = {
    "CFTV-0412": -0.05, "PMV-0087": -0.45, "SAT-0215": -1.60, "SCA-0031": -0.90,
    "CBX-1103": 0.00, "CBX-1121": -0.70, "CFTV-0455": 0.05, "PMV-0102": -1.40,
}

# --------------------------------------------------------------------------
# 2. INDICE DE SAUDE (IS)
# --------------------------------------------------------------------------
PESOS = {"disp": 0.30, "alarmes": 0.25, "tecnico": 0.20, "manut": 0.15, "idade": 0.10}
LIMITE_NORMAL = 70
LIMITE_CRITICO = 40
JANELA_REGRESSAO = 14   # dias usados na regressao (janela movel)
R2_MINIMO = 0.6         # abaixo disso a reta nao explica bem os dados: tendencia ignorada


def limitar(x, minimo=0.0, maximo=100.0):
    return max(minimo, min(maximo, x))


def nota_disponibilidade(d):
    """100% -> 100 ; 90% -> 50 ; 80% ou menos -> 0 (funcao linear)."""
    return limitar((d - 80.0) / 20.0 * 100.0)


def nota_alarmes(leves, medios, graves, k=0.04):
    """Alarmes ponderados pela severidade com decaimento exponencial.
    A = 1*leves + 3*medios + 6*graves ; nota = 100 * e^(-k*A)."""
    a = 1 * leves + 3 * medios + 6 * graves
    return 100.0 * math.exp(-k * a), a


def normalizar_tecnico(tipo, valor):
    """Cada tipo de equipamento tem um sinal tecnico proprio, convertido para 0-100."""
    if tipo == "CFTV":      # perda de pacotes de video (%): 0% -> 100 ; 10% -> 0
        return limitar(100 - 10 * valor)
    if tipo == "PMV":       # pixels/LEDs funcionais (%): 100% -> 100 ; 90% -> 0
        return limitar((valor - 90) / 10 * 100)
    if tipo in ("SAT", "SCA"):  # completude dos registros (%): ja esta em 0-100
        return limitar(valor)
    if tipo == "Callbox":   # tensao da bateria (V): 12,8V -> 100 ; 11,5V -> 0
        return limitar((valor - 11.5) / (12.8 - 11.5) * 100)
    raise ValueError(tipo)


def nota_manutencao(dias, intervalo):
    """Dentro do prazo -> 100 ; cai linearmente ate 0 quando atinge 2x o intervalo."""
    r = dias / intervalo
    if r <= 1:
        return 100.0
    return limitar(100 * (2 - r))


def nota_idade(instalacao, vida_util_anos):
    """Desgaste quadratico: novo -> 100 ; metade da vida -> 75 ; fim da vida -> 0."""
    idade = (HOJE - date.fromisoformat(instalacao)).days / 365.25
    return limitar(100 * (1 - (idade / vida_util_anos) ** 2)), idade


def indice_saude(eq):
    s_disp = nota_disponibilidade(eq["disponibilidade_30d"])
    s_alarm, a_pond = nota_alarmes(eq["alarmes_leves"], eq["alarmes_medios"], eq["alarmes_graves"])
    s_tec = normalizar_tecnico(eq["tipo"], eq["indicador_tecnico"])
    s_man = nota_manutencao(eq["dias_desde_preventiva"], eq["intervalo_preventiva_dias"])
    s_idade, idade = nota_idade(eq["instalacao"], eq["vida_util_anos"])

    is_bruto = (PESOS["disp"] * s_disp + PESOS["alarmes"] * s_alarm + PESOS["tecnico"] * s_tec
                + PESOS["manut"] * s_man + PESOS["idade"] * s_idade)

    # Travas: um defeito grave nao pode ser "escondido" pela media
    is_final, trava = is_bruto, ""
    if eq["estado"] == "Falha":
        is_final, trava = min(is_final, 20), "equipamento em falha (teto 20)"
    elif eq["alarme_grave_ativo"]:
        is_final, trava = min(is_final, 39), "alarme grave ativo (teto 39)"

    return dict(s_disp=s_disp, s_alarm=s_alarm, a_pond=a_pond, s_tec=s_tec, s_man=s_man,
                s_idade=s_idade, idade_anos=idade, is_bruto=is_bruto, is_final=is_final, trava=trava)


def classificar(is_valor):
    if is_valor >= LIMITE_NORMAL:
        return "Normal"
    if is_valor >= LIMITE_CRITICO:
        return "Atencao"
    return "Critico"


# --------------------------------------------------------------------------
# 3. CRITICIDADE OPERACIONAL E RISCO
# --------------------------------------------------------------------------
CRITICIDADE_BASE = {"CFTV": 3, "PMV": 3, "SAT": 2, "SCA": 3, "Callbox": 3}


def criticidade(eq):
    """1 (baixo impacto) a 5 (impacto muito alto)."""
    c = CRITICIDADE_BASE[eq["tipo"]]
    if eq["trecho_critico"]:
        c += 1          # serra, neblina, historico de acidentes
    if not eq["redundante"]:
        c += 1          # nenhum outro equipamento cobre a mesma funcao no trecho
    return int(limitar(c, 1, 5))


def risco(is_valor, crit):
    """Risco = probabilidade de falha (100 - IS) x impacto (C/5). Escala 0-100."""
    return (100 - is_valor) * crit / 5


# --------------------------------------------------------------------------
# 4. REGRESSAO LINEAR SIMPLES (feita "na mao", sem biblioteca)
# --------------------------------------------------------------------------
def simular_historico(eq_id, is_atual, dias=30):
    """Gera uma serie diaria de IS terminando no valor atual (dado simulado)."""
    b = TENDENCIA_SIMULADA[eq_id]
    serie = []
    for t in range(dias):
        ruido = random.gauss(0, 1.2)
        valor = is_atual - b * (dias - 1 - t) + ruido
        serie.append(limitar(valor))
    serie[-1] = is_atual
    return serie


def regressao_linear(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y))
    sxx = sum((xi - mx) ** 2 for xi in x)
    b = sxy / sxx
    a = my - b * mx
    ss_res = sum((yi - (a + b * xi)) ** 2 for xi, yi in zip(x, y))
    ss_tot = sum((yi - my) ** 2 for yi in y)
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0.0
    return a, b, r2


def dias_ate_limite(a, b, x_atual, is_atual, limite=LIMITE_CRITICO):
    """Quantos dias ate a reta cruzar o limite.
    None = nao esta caindo, ou o equipamento ja esta abaixo do limite."""
    if b >= 0 or is_atual < limite:
        return None
    x_cruza = (limite - a) / b
    return max(0.0, x_cruza - x_atual)


# --------------------------------------------------------------------------
# 5. REGRAS DE DECISAO
# --------------------------------------------------------------------------
ACOES = ["Monitorar", "Inspecionar", "Programar manutencao", "Priorizar atendimento"]
PRAZOS = {"Monitorar": "rotina", "Inspecionar": "ate 7 dias",
          "Programar manutencao": "ate 72 h", "Priorizar atendimento": "ate 4 h"}


def recomendar(is_valor, crit, rsk, b, dias_lim, estado):
    if rsk >= 50:
        nivel = 3
    elif rsk >= 30:
        nivel = 2
    elif rsk >= 15:
        nivel = 1
    else:
        nivel = 0
    motivos = [f"risco {rsk:.1f}"]

    if estado == "Falha" and crit >= 4:
        nivel = 3
        motivos.append("falha em ativo de alta criticidade")
    if dias_lim is not None and dias_lim <= 30 and nivel < 3:
        nivel += 1
        motivos.append(f"tendencia cruza IS 40 em {dias_lim:.0f} dias")
    if b <= -1.0 and (dias_lim is not None or estado == "Falha"):
        motivos.append("degradacao acelerada")
    return ACOES[nivel], "; ".join(motivos)


# --------------------------------------------------------------------------
# 6. ESTRUTURAS DE DADOS: busca e ordenacao
# --------------------------------------------------------------------------
def busca_binaria(lista_ordenada, chave, campo):
    ini, fim, passos = 0, len(lista_ordenada) - 1, 0
    while ini <= fim:
        passos += 1
        meio = (ini + fim) // 2
        valor = lista_ordenada[meio][campo]
        if valor == chave:
            return lista_ordenada[meio], passos
        if valor < chave:
            ini = meio + 1
        else:
            fim = meio - 1
    return None, passos


def merge_sort(lista, chave, decrescente=False):
    if len(lista) <= 1:
        return lista
    meio = len(lista) // 2
    esq = merge_sort(lista[:meio], chave, decrescente)
    dir_ = merge_sort(lista[meio:], chave, decrescente)
    res, i, j = [], 0, 0
    while i < len(esq) and j < len(dir_):
        cond = esq[i][chave] >= dir_[j][chave] if decrescente else esq[i][chave] <= dir_[j][chave]
        if cond:
            res.append(esq[i]); i += 1
        else:
            res.append(dir_[j]); j += 1
    return res + esq[i:] + dir_[j:]


# --------------------------------------------------------------------------
# 7. EXECUCAO
# --------------------------------------------------------------------------
def main():
    os.makedirs(DIR_DADOS, exist_ok=True)
    os.makedirs(DIR_IMG, exist_ok=True)

    resultados, historicos = [], {}
    for eq in EQUIPAMENTOS:
        r = indice_saude(eq)
        serie = simular_historico(eq["id"], r["is_final"])
        x = list(range(len(serie)))[-JANELA_REGRESSAO:]
        y = serie[-JANELA_REGRESSAO:]
        a, b, r2 = regressao_linear(x, y)
        # conferencia com numpy
        b_np, a_np = np.polyfit(x, y, 1)
        assert abs(b - b_np) < 1e-9 and abs(a - a_np) < 1e-9
        confiavel = r2 >= R2_MINIMO
        d_lim = dias_ate_limite(a, b, x[-1], r["is_final"]) if confiavel else None
        d_70 = dias_ate_limite(a, b, x[-1], r["is_final"], LIMITE_NORMAL) if confiavel else None
        c = criticidade(eq)
        rsk = risco(r["is_final"], c)
        acao, motivo = recomendar(r["is_final"], c, rsk, b, d_lim, eq["estado"])
        historicos[eq["id"]] = (serie, a, b, r2)
        resultados.append({**eq, **r, "classe": classificar(r["is_final"]), "criticidade": c,
                           "risco": rsk, "reg_a": a, "reg_b": b, "reg_r2": r2,
                           "dias_ate_critico": d_lim, "dias_ate_atencao": d_70, "acao": acao, "prazo": PRAZOS[acao],
                           "motivo": motivo})

    # ---------- impressao ----------
    print("\n=== INDICE DE SAUDE ===")
    print(f"{'ID':10} {'Disp':>5} {'Alarm':>6} {'Tec':>5} {'Man':>5} {'Idade':>6} {'IS':>6} {'Classe':8} trava")
    for r in resultados:
        print(f"{r['id']:10} {r['s_disp']:5.1f} {r['s_alarm']:6.1f} {r['s_tec']:5.1f} {r['s_man']:5.1f} "
              f"{r['s_idade']:6.1f} {r['is_final']:6.1f} {r['classe']:8} {r['trava']}")

    fila = merge_sort(resultados, "risco", decrescente=True)
    print("\n=== FILA DE PRIORIDADE (merge sort por risco) ===")
    for r in fila:
        d = "-" if r["dias_ate_critico"] is None else (">90" if r["dias_ate_critico"] > 90 else f"{r['dias_ate_critico']:.0f}")
        print(f"{r['id']:10} IS={r['is_final']:5.1f} C={r['criticidade']} risco={r['risco']:5.1f} "
              f"b={r['reg_b']:+.2f}/dia R2={r['reg_r2']:.2f} dias_ate_40={d:>4} -> {r['acao']} ({r['motivo']})")

    por_km = merge_sort([r for r in resultados if r["rodovia"] == "RD-101"], "km")
    achado, passos = busca_binaria(por_km, 66.8, "km")
    print(f"\nBusca binaria RD-101 km 66.8 -> {achado['id']} em {passos} passos")

    heap = [(-r["risco"], r["id"]) for r in resultados]
    heapq.heapify(heap)
    print("Proximo da fila (heap):", heapq.heappop(heap)[1])

    # ---------- CSVs ----------
    campos_cad = ["id", "tipo", "descricao", "rodovia", "km", "sentido", "lat", "lon", "instalacao",
                  "vida_util_anos", "estado", "trecho_critico", "redundante", "disponibilidade_30d",
                  "alarmes_leves", "alarmes_medios", "alarmes_graves", "alarme_grave_ativo",
                  "indicador_tecnico", "dias_desde_preventiva", "intervalo_preventiva_dias"]
    with open(os.path.join(DIR_DADOS, "equipamentos_simulados.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos_cad)
        w.writeheader()
        for eq in EQUIPAMENTOS:
            w.writerow({k: eq[k] for k in campos_cad})

    campos_res = ["id", "tipo", "s_disp", "s_alarm", "s_tec", "s_man", "s_idade", "is_bruto", "is_final",
                  "trava", "classe", "criticidade", "risco", "reg_b", "reg_r2", "dias_ate_atencao", "dias_ate_critico",
                  "acao", "prazo", "motivo"]
    with open(os.path.join(DIR_DADOS, "resultado_diagnostico.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos_res)
        w.writeheader()
        for r in fila:
            linha = {}
            for k in campos_res:
                v = r[k]
                linha[k] = round(v, 2) if isinstance(v, float) else ("" if v is None else v)
            w.writerow(linha)

    with open(os.path.join(DIR_DADOS, "historico_indice_saude.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["data", "id", "indice_saude"])
        for eq_id, (serie, *_r) in historicos.items():
            for t, v in enumerate(serie):
                w.writerow([(HOJE - timedelta(days=len(serie) - 1 - t)).isoformat(), eq_id, round(v, 1)])

    gerar_graficos(resultados, historicos)
    return resultados


# --------------------------------------------------------------------------
# 8. GRAFICOS
# --------------------------------------------------------------------------
COR = {"Normal": "#2E8B57", "Atencao": "#E0A100", "Critico": "#C0392B"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False})
NOME_CLASSE = {"Normal": "Normal", "Atencao": "Atenção", "Critico": "Crítico"}


def gerar_graficos(res, hist):
    # 8.1 Comparacao do IS
    ordem = sorted(res, key=lambda r: r["is_final"])
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.barh([r["id"] for r in ordem], [r["is_final"] for r in ordem],
            color=[COR[r["classe"]] for r in ordem])
    for i, r in enumerate(ordem):
        ax.text(r["is_final"] + 1, i, f"{r['is_final']:.1f}", va="center")
    ax.axvline(LIMITE_NORMAL, ls="--", c="gray", lw=1)
    ax.axvline(LIMITE_CRITICO, ls="--", c="gray", lw=1)
    ax.set_xlim(0, 105)
    ax.set_xlabel("Índice de Saúde (0–100)")
    ax.set_title("Comparação do Índice de Saúde dos ativos (dados simulados)")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=v, label=NOME_CLASSE[k]) for k, v in COR.items()],
              loc="lower right", frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(DIR_IMG, "comparacao_indice_saude.png"), dpi=150)
    plt.close(fig)

    # 8.2 Tendencia com regressao
    escolhidos = ["CFTV-0412", "SCA-0031", "PMV-0102", "SAT-0215"]
    cores = ["#2E8B57", "#E0A100", "#1f6fb2", "#C0392B"]
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    for eq_id, cor in zip(escolhidos, cores):
        serie, a, b, r2 = hist[eq_id]
        x = np.arange(len(serie))
        ax.plot(x, serie, "o", ms=3, color=cor, alpha=0.6)
        xf = np.arange(len(serie) - JANELA_REGRESSAO, len(serie) + 10)
        ax.plot(xf, a + b * xf, "-", color=cor, lw=1.6,
                label=f"{eq_id}: b = {b:+.2f} pts/dia (R² = {r2:.2f})")
    ax.axhspan(0, LIMITE_CRITICO, color=COR["Critico"], alpha=0.06)
    ax.axhspan(LIMITE_CRITICO, LIMITE_NORMAL, color=COR["Atencao"], alpha=0.06)
    ax.axvline(29, color="gray", lw=0.8, ls=":")
    ax.text(29.5, 98, "hoje", color="gray", fontsize=8)
    ax.set_ylim(0, 105)
    ax.axvspan(len(serie) - JANELA_REGRESSAO, 29, color="#1f6fb2", alpha=0.04)
    ax.set_xlabel("Dia (30 dias de histórico; reta ajustada nos últimos 14 dias + projeção de 10)")
    ax.set_ylabel("Índice de Saúde")
    ax.set_title("Tendência do Índice de Saúde – regressão linear simples")
    ax.legend(fontsize=8, frameon=False, loc="lower left")
    fig.tight_layout()
    fig.savefig(os.path.join(DIR_IMG, "tendencia_regressao.png"), dpi=150)
    plt.close(fig)

    # 8.3 Matriz de priorizacao
    fig, ax = plt.subplots(figsize=(7.5, 5))
    xs = np.linspace(0, 100, 200)
    ys = np.linspace(0.5, 5.5, 200)
    X, Y = np.meshgrid(xs, ys)
    R = (100 - X) * Y / 5
    niveis = [0, 15, 30, 50, 100]
    cores_z = ["#e8f5ec", "#fdf6dc", "#fde3c8", "#f7cfcb"]
    ax.contourf(X, Y, R, levels=niveis, colors=cores_z)
    desloc = {"CFTV-0412": (-10, 8), "PMV-0102": (-22, -16), "SCA-0031": (4, 8)}
    for r in res:
        ax.scatter(r["is_final"], r["criticidade"], s=70, color=COR[r["classe"]], edgecolor="k", zorder=3)
        ax.annotate(r["id"], (r["is_final"], r["criticidade"]), xytext=desloc.get(r["id"], (5, 6)),
                    textcoords="offset points", fontsize=8)
    estilo = dict(fontsize=8.5, ha="center", style="italic", color="#444")
    ax.text(93, 1.2, "Monitorar", **estilo)
    ax.text(75, 2.6, "Inspecionar", **estilo)
    ax.text(55, 2.85, "Programar\nmanutenção", **estilo)
    ax.text(18, 4.55, "Priorizar\natendimento", **estilo)
    ax.set_xlim(0, 100); ax.set_ylim(0.5, 5.5)
    ax.invert_xaxis()
    ax.set_xlabel("Índice de Saúde  (← pior)")
    ax.set_ylabel("Criticidade operacional (1–5)")
    ax.set_title("Matriz de priorização: risco = (100 − IS) × C / 5")
    fig.tight_layout()
    fig.savefig(os.path.join(DIR_IMG, "matriz_priorizacao.png"), dpi=150)
    plt.close(fig)

    # 8.4 Prototipo do painel
    fig = plt.figure(figsize=(13, 7.5))
    fig.patch.set_facecolor("#f4f6f8")
    gs = fig.add_gridspec(3, 4, height_ratios=[0.55, 2, 2], hspace=0.45, wspace=0.35)
    fig.suptitle("CMA – Painel Operacional (protótipo com dados simulados)", fontsize=15, x=0.02, ha="left", y=0.98)
    kpis = [("Ativos monitorados", f"{len(res)}", "#34495e"),
            ("Em estado crítico", f"{sum(r['classe'] == 'Critico' for r in res)}", COR["Critico"]),
            ("Em atenção", f"{sum(r['classe'] == 'Atencao' for r in res)}", COR["Atencao"]),
            ("IS médio da rede", f"{np.mean([r['is_final'] for r in res]):.1f}", "#1f6fb2")]
    for i, (t, v, c) in enumerate(kpis):
        ax = fig.add_subplot(gs[0, i])
        ax.set_facecolor("white"); ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(True); s.set_color("#d0d5da")
        ax.text(0.05, 0.62, t, fontsize=10, color="#555", transform=ax.transAxes)
        ax.text(0.05, 0.12, v, fontsize=20, weight="bold", color=c, transform=ax.transAxes)

    ax = fig.add_subplot(gs[1:, 0:2])
    ax.set_facecolor("white")
    ax.plot([-46.84, -46.78, -46.70, -46.58, -46.50], [-23.03, -23.09, -23.18, -23.32, -23.50], c="#999", lw=3, zorder=1)
    ax.plot([-46.50, -46.47, -46.40, -46.31, -46.22], [-23.55, -23.53, -23.48, -23.44, -23.40], c="#999", lw=3, zorder=1)
    ax.text(-46.80, -23.02, "RD-101", color="#777"); ax.text(-46.30, -23.37, "RD-202", color="#777")
    for r in res:
        ax.scatter(r["lon"], r["lat"], s=60 + r["criticidade"] * 30, color=COR[r["classe"]], edgecolor="k", zorder=3)
        ax.annotate(f"{r['id']}\nIS {r['is_final']:.0f}", (r["lon"], r["lat"]), xytext=(11, -6),
                    textcoords="offset points", fontsize=7.5)
    ax.set_xlim(-46.92, -46.12)
    ax.set_title("Mapa dos ativos (cor = condição, tamanho = criticidade)", fontsize=10, loc="left")
    ax.set_xticks([]); ax.set_yticks([])

    ax = fig.add_subplot(gs[1, 2:])
    ax.set_facecolor("white")
    for eq_id, cor in zip(["SCA-0031", "PMV-0102", "CFTV-0412"], ["#E0A100", "#1f6fb2", "#2E8B57"]):
        serie, a, b, _ = hist[eq_id]
        ax.plot(serie, color=cor, lw=1.4, label=eq_id)
        ax.plot([16, 39], [a + b * 16, a + b * 39], color=cor, lw=0.8, ls="--")
    ax.axhline(LIMITE_CRITICO, c=COR["Critico"], lw=0.8, ls=":")
    ax.axhline(LIMITE_NORMAL, c=COR["Atencao"], lw=0.8, ls=":")
    ax.set_ylim(20, 100)
    ax.set_title("Tendência do IS (30 dias + projeção)", fontsize=10, loc="left")
    ax.legend(fontsize=7.5, frameon=False, ncol=3, loc="lower left")

    ax = fig.add_subplot(gs[2, 2:])
    ax.axis("off")
    ax.set_title("Fila de atendimento recomendada", fontsize=10, loc="left")
    fila = sorted(res, key=lambda r: -r["risco"])[:6]
    tabela = [[r["id"], f"{r['is_final']:.0f}", str(r["criticidade"]), f"{r['risco']:.0f}",
               r["acao"].replace("manutencao", "manutenção")] for r in fila]
    t = ax.table(cellText=tabela, colLabels=["Ativo", "IS", "C", "Risco", "Ação"],
                 loc="upper left", cellLoc="left", colWidths=[0.2, 0.09, 0.07, 0.1, 0.42])
    t.auto_set_font_size(False); t.set_fontsize(8.5); t.scale(1, 1.35)
    for (i, j), cel in t.get_celld().items():
        cel.set_edgecolor("#d0d5da")
        if i == 0:
            cel.set_facecolor("#34495e"); cel.get_text().set_color("white")
        elif j == 4:
            cor_acao = {"Priorizar atendimento": COR["Critico"], "Programar manutencao": "#d35400",
                        "Inspecionar": COR["Atencao"], "Monitorar": COR["Normal"]}
            cel.get_text().set_color(cor_acao[fila[i - 1]["acao"]])
    fig.savefig(os.path.join(DIR_IMG, "prototipo_painel.png"), dpi=130, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    main()
