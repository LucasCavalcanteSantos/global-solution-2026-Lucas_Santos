"""
=============================================================
  SISTEMA DE MONITORAMENTO - ESTAÇÃO ORBITAL ALPHA-7
  Global Solution 2026 - FIAP
=============================================================
"""

import csv
import os
from collections import deque

# ─────────────────────────────────────────────
# 1. LEITURA DOS DADOS DO ARQUIVO CSV
# ─────────────────────────────────────────────

def carregar_dados(caminho_csv):
    """
    Lê o arquivo CSV de telemetria e retorna os blocos de dados
    separados por seção (módulos, energia, ambiente, log).
    """
    dados = {
        "modulos": {},
        "energia": [],
        "ambiente": {},
        "log": []
    }

    if not os.path.exists(caminho_csv):
        print(f"[ERRO] Arquivo '{caminho_csv}' não encontrado.")
        return dados

    with open(caminho_csv, newline='', encoding='utf-8') as f:
        secao_atual = None
        reader = csv.reader(f)

        for linha in reader:
            # Ignora linhas vazias
            if not any(linha):
                continue

            # Detecta cabeçalhos de seção
            if linha[0] == "modulo":
                secao_atual = "modulos"
                continue
            elif linha[0] == "horario" and "geracao_kWh" in linha:
                secao_atual = "energia"
                continue
            elif linha[0] == "variavel":
                secao_atual = "ambiente"
                continue
            elif linha[0] == "evento":
                secao_atual = "log"
                continue

            # Popula cada seção
            if secao_atual == "modulos":
                dados["modulos"][linha[0]] = int(linha[1])

            elif secao_atual == "energia":
                dados["energia"].append({
                    "horario": linha[0],
                    "geracao": float(linha[1]),
                    "consumo": float(linha[2]),
                    "reserva": float(linha[3])
                })

            elif secao_atual == "ambiente":
                dados["ambiente"][linha[0]] = float(linha[1])

            elif secao_atual == "log":
                dados["log"].append({
                    "tipo": linha[0],
                    "horario": linha[1],
                    "descricao": linha[2]
                })

    return dados


# ─────────────────────────────────────────────
# 2. ESTRUTURAS DE DADOS
# ─────────────────────────────────────────────

def montar_estruturas(dados):
    """
    Organiza os dados em estruturas computacionais:
    - Dicionário: status dos módulos
    - Lista: série temporal de energia
    - Fila (deque): alertas pendentes por ordem de chegada
    - Pilha (lista): últimos eventos críticos analisados
    - Matriz: leituras de energia por horário x variável
    """

    # DICIONÁRIO: acesso rápido ao status de cada módulo
    modulos = dados["modulos"]  # ex: {"suporte_vida": 1, "comunicacao": 0, ...}

    # LISTA: série temporal de geração e consumo
    serie_energia = dados["energia"]  # lista de dicts ordenada por horário

    # FILA: alertas pendentes (ordem de chegada)
    fila_alertas = deque()
    for evento in dados["log"]:
        if evento["tipo"] in ("ALERTA", "CRITICO"):
            fila_alertas.append(evento)

    # PILHA: últimos eventos críticos analisados (LIFO)
    pilha_criticos = []
    for evento in dados["log"]:
        if evento["tipo"] == "CRITICO":
            pilha_criticos.append(evento)

    # HIERARQUIA (dicionário aninhado): estrutura da missão
    hierarquia = {
        "energia": {
            "solar": serie_energia[-1]["geracao"],
            "reserva_pct": serie_energia[-1]["reserva"]
        },
        "habitat": {
            "temperatura_interna": dados["ambiente"].get("temperatura_interna"),
            "comunicacao": dados["ambiente"].get("qualidade_comunicacao")
        }
    }

    # MATRIZ: leituras de energia [horário][variável]
    # Linhas = horários, Colunas = [geracao, consumo, reserva]
    matriz_energia = []
    for leitura in serie_energia:
        matriz_energia.append([leitura["geracao"], leitura["consumo"], leitura["reserva"]])

    return modulos, serie_energia, fila_alertas, pilha_criticos, hierarquia, matriz_energia


# ─────────────────────────────────────────────
# 3. REGRAS LÓGICAS E DIAGNÓSTICO
# ─────────────────────────────────────────────

def diagnosticar(modulos, ambiente, serie_energia):
    """
    Aplica regras lógicas com IF/ELIF/ELSE e operadores AND/OR/NOT
    para classificar o estado operacional da missão.

    Expressão booleana principal:
      CRITICO = (NOT comunicacao) AND (reserva < 30)
              OR (NOT suporte_vida)
              OR (radiacao > 5.0)

      ALERTA  = (reserva < 50) OR (NOT comunicacao)
              OR (radiacao > 2.5) OR (consumo > geracao AND reserva < 60)
    """

    reserva_atual = serie_energia[-1]["reserva"]
    geracao_atual = serie_energia[-1]["geracao"]
    consumo_atual = serie_energia[-1]["consumo"]

    comunicacao   = bool(modulos.get("comunicacao", 0))
    suporte_vida  = bool(modulos.get("suporte_vida", 1))
    radiacao      = ambiente.get("radiacao", 0.0)

    # ── Regra 1: Status crítico
    # Condição: comunicação falhou E reserva crítica, OU suporte à vida falhou, OU radiação letal
    critico = (
        (not comunicacao and reserva_atual < 30)
        or (not suporte_vida)
        or (radiacao > 5.0)
    )

    # ── Regra 2: Status de alerta
    # Condição: reserva baixa OU sem comunicação OU radiação elevada OU consumo > geração com reserva baixa
    alerta = (
        (reserva_atual < 50)
        or (not comunicacao)
        or (radiacao > 2.5)
        or (consumo_atual > geracao_atual and reserva_atual < 60)
    )

    # ── Regra 3: Classificação final
    if critico:
        status = "CRITICO"
        cor    = "🔴"
    elif alerta:
        status = "ALERTA"
        cor    = "🟡"
    else:
        status = "NORMAL"
        cor    = "🟢"

    return status, cor, {
        "reserva_atual": reserva_atual,
        "geracao_atual": geracao_atual,
        "consumo_atual": consumo_atual,
        "comunicacao": comunicacao,
        "suporte_vida": suporte_vida,
        "radiacao": radiacao
    }


# ─────────────────────────────────────────────
# 4. GERAÇÃO DE ALERTAS E RECOMENDAÇÕES
# ─────────────────────────────────────────────

def gerar_alertas(modulos, ambiente, serie_energia):
    """
    Gera alertas automáticos classificados por severidade
    e fornece recomendações técnicas para cada situação.
    Retorna lista de tuplas (severidade, mensagem, recomendacao).
    """
    alertas = []

    reserva   = serie_energia[-1]["reserva"]
    geracao   = serie_energia[-1]["geracao"]
    consumo   = serie_energia[-1]["consumo"]
    radiacao  = ambiente.get("radiacao", 0.0)

    # ── Alerta: comunicação
    if not bool(modulos.get("comunicacao", 1)):
        alertas.append((
            "CRITICO",
            "Módulo de comunicação OFFLINE",
            "Acionar protocolo de comunicação de emergência (freq. 243 MHz). "
            "Verificar antenas e reinicializar transceptor."
        ))

    # ── Alerta: reserva energética
    if reserva < 25:
        alertas.append((
            "CRITICO",
            f"Reserva energética em {reserva}% — risco iminente de apagão",
            "Desligar imediatamente laboratório, aquecedores não essenciais e sistemas de baixa prioridade. "
            "Manter somente suporte à vida e comunicação de emergência."
        ))
    elif reserva < 50:
        alertas.append((
            "ALERTA",
            f"Reserva energética em {reserva}% — abaixo do limiar seguro (50%)",
            "Ativar modo de economia de energia. "
            "Reduzir consumo do laboratório e armazenamento em 40%."
        ))

    # ── Alerta: balanço energético negativo
    if consumo > geracao:
        deficit = consumo - geracao
        alertas.append((
            "ALERTA",
            f"Consumo ({consumo} kWh) superior à geração ({geracao} kWh) — déficit de {deficit:.1f} kWh",
            "Redirecionar painéis solares. Verificar sombreamento orbital. "
            "Reduzir cargas não críticas até equilibrar o balanço."
        ))

    # ── Alerta: radiação
    if radiacao > 5.0:
        alertas.append((
            "CRITICO",
            f"Radiação em {radiacao} mSv/h — nível letal detectado",
            "Evacuar módulos externos. Recolher tripulação ao núcleo blindado. "
            "Acionar escudos de radiação."
        ))
    elif radiacao > 2.5:
        alertas.append((
            "ALERTA",
            f"Radiação em {radiacao} mSv/h — acima do limiar operacional (2.5 mSv/h)",
            "Limitar atividades externas. Usar EPIs de radiação. "
            "Monitorar dosimetria individual da tripulação."
        ))

    # ── Alerta: suporte à vida
    if not bool(modulos.get("suporte_vida", 1)):
        alertas.append((
            "CRITICO",
            "Módulo de suporte à vida OFFLINE — EMERGÊNCIA MÁXIMA",
            "Acionar sistemas de backup de oxigênio imediatamente. "
            "Iniciar protocolo de evacuação de emergência."
        ))

    # Ordena: CRITICO primeiro, depois ALERTA, depois NORMAL
    ordem = {"CRITICO": 0, "ALERTA": 1, "NORMAL": 2}
    alertas.sort(key=lambda x: ordem.get(x[0], 3))

    return alertas


# ─────────────────────────────────────────────
# 5. ANÁLISE E PREVISÃO (REGRESSÃO LINEAR SIMPLES)
# ─────────────────────────────────────────────

def prever_reserva(serie_energia):
    """
    Aplica regressão linear simples (sem bibliotecas externas)
    sobre a série histórica de reserva energética para prever
    o valor no próximo ciclo (próximas 3 horas).

    Fórmula: y = a + b*x
      b = (n*Σxy - Σx*Σy) / (n*Σx² - (Σx)²)
      a = (Σy - b*Σx) / n
    """
    n = len(serie_energia)
    x_vals = list(range(n))                           # 0, 1, 2, ...
    y_vals = [leitura["reserva"] for leitura in serie_energia]

    soma_x  = sum(x_vals)
    soma_y  = sum(y_vals)
    soma_xy = sum(x_vals[i] * y_vals[i] for i in range(n))
    soma_x2 = sum(x ** 2 for x in x_vals)

    # Coeficiente angular (tendência)
    b = (n * soma_xy - soma_x * soma_y) / (n * soma_x2 - soma_x ** 2)
    # Intercepto
    a = (soma_y - b * soma_x) / n

    # Previsão para o próximo ponto (x = n)
    x_futuro   = n
    y_previsto = a + b * x_futuro

    # Garante que a reserva não seja negativa
    y_previsto = max(0.0, y_previsto)

    return round(y_previsto, 1), round(b, 2), round(a, 2)


# ─────────────────────────────────────────────
# 6. EXIBIÇÃO DO RELATÓRIO
# ─────────────────────────────────────────────

def exibir_relatorio(dados, modulos, serie_energia, fila_alertas,
                     pilha_criticos, hierarquia, matriz_energia):
    """Exibe o relatório completo no terminal."""

    sep = "=" * 62

    print(f"\n{sep}")
    print("   SISTEMA DE MONITORAMENTO — ESTAÇÃO ORBITAL ALPHA-7")
    print(sep)

    # ── Status dos módulos
    print("\n📋 STATUS DOS MÓDULOS CRÍTICOS")
    print("-" * 40)
    for modulo, status in modulos.items():
        icone = "✅ NORMAL" if status == 1 else "❌ FALHA"
        print(f"  {modulo:<20} {icone}")

    # ── Leituras ambientais
    print("\n🌡️  VARIÁVEIS AMBIENTAIS")
    print("-" * 40)
    for var, val in dados["ambiente"].items():
        print(f"  {var:<30} {val}")

    # ── Matriz de energia
    print("\n⚡ MATRIZ DE ENERGIA (Geração | Consumo | Reserva%)")
    print("-" * 50)
    print(f"  {'Horário':<8} {'Geração':>10} {'Consumo':>10} {'Reserva':>10}")
    for i, leitura in enumerate(serie_energia):
        linha = matriz_energia[i]
        print(f"  {leitura['horario']:<8} {linha[0]:>9.1f} {linha[1]:>10.1f} {linha[2]:>9.1f}%")

    # ── Diagnóstico geral
    status, cor, detalhes = diagnosticar(modulos, dados["ambiente"], serie_energia)
    print(f"\n{sep}")
    print(f"  DIAGNÓSTICO GERAL: {cor} {status}")
    print(sep)

    # ── Alertas automáticos
    print("\n🚨 ALERTAS AUTOMÁTICOS (ordenados por prioridade)")
    print("-" * 62)
    alertas = gerar_alertas(modulos, dados["ambiente"], serie_energia)
    if not alertas:
        print("  Nenhum alerta ativo.")
    for sev, msg, rec in alertas:
        icone = "🔴" if sev == "CRITICO" else "🟡"
        print(f"\n  {icone} [{sev}] {msg}")
        print(f"     ➤ {rec}")

    # ── Fila de alertas do log
    print("\n📥 FILA DE ALERTAS DO LOG (ordem de chegada)")
    print("-" * 62)
    for evento in list(fila_alertas):
        print(f"  [{evento['horario']}] {evento['tipo']} — {evento['descricao']}")

    # ── Pilha de eventos críticos
    print("\n📚 PILHA DE EVENTOS CRÍTICOS (último analisado no topo)")
    print("-" * 62)
    for evento in reversed(pilha_criticos):
        print(f"  [{evento['horario']}] {evento['descricao']}")

    # ── Hierarquia da missão
    print("\n🗂️  HIERARQUIA DA MISSÃO")
    print("-" * 40)
    for sistema, subitens in hierarquia.items():
        print(f"  [{sistema.upper()}]")
        for k, v in subitens.items():
            print(f"    └─ {k}: {v}")

    # ── Previsão
    print(f"\n{sep}")
    print("  ANÁLISE E PREVISÃO — RESERVA ENERGÉTICA")
    print(sep)
    reservas = [l["reserva"] for l in serie_energia]
    horarios = [l["horario"] for l in serie_energia]
    print(f"  Dados históricos: {list(zip(horarios, reservas))}")
    y_prev, b, a = prever_reserva(serie_energia)
    print(f"\n  Regressão linear: y = {a} + {b} * x")
    print(f"  Tendência: {'📉 QUEDA' if b < 0 else '📈 ALTA'} de {abs(b):.2f}% por ciclo")
    print(f"  PREVISÃO para o próximo ciclo: {y_prev}%")

    if y_prev < 15:
        print("  ⚠️  DECISÃO: Reserva prevista crítica — iniciar desligamento emergencial.")
    elif y_prev < 30:
        print("  ⚠️  DECISÃO: Reserva prevista baixa — reduzir consumo imediatamente.")
    else:
        print("  ✅  DECISÃO: Reserva prevista aceitável — manter modo de economia.")

    print(f"\n{sep}\n")


# ─────────────────────────────────────────────
# 7. VERIFICAÇÃO DE INCONSISTÊNCIAS
# ─────────────────────────────────────────────

def verificar_inconsistencias(dados):
    """
    Detecta inconsistências nos dados de telemetria.
    Exemplo proposital: sensor de temperatura externa retornou
    valor nulo (registrado no log como FALHA_SENSOR).
    """
    print("\n🔍 VERIFICAÇÃO DE INCONSISTÊNCIAS")
    print("-" * 50)
    inconsistencias = []

    # Verifica se temperatura externa é extremamente atípica ou ausente no log
    temp_ext = dados["ambiente"].get("temperatura_externa")
    if temp_ext is None:
        inconsistencias.append("Temperatura externa: valor AUSENTE (sensor falhou).")
    elif temp_ext > 100 or temp_ext < -200:
        inconsistencias.append(f"Temperatura externa: {temp_ext}°C fora da faixa plausível.")

    # Verifica se há evento FALHA_SENSOR no log
    for evento in dados["log"]:
        if evento["tipo"] == "FALHA_SENSOR":
            inconsistencias.append(
                f"[{evento['horario']}] Falha de sensor registrada: {evento['descricao']}"
            )

    # Verifica comunicação: módulo offline mas sem registro de alerta no log
    if dados["modulos"].get("comunicacao") == 0:
        tem_alerta_com = any(
            "comunica" in e["descricao"].lower() for e in dados["log"]
        )
        if not tem_alerta_com:
            inconsistencias.append(
                "Comunicação offline sem registro de alerta correspondente no log."
            )

    if inconsistencias:
        for inc in inconsistencias:
            print(f"  ⚠️  {inc}")
    else:
        print("  Nenhuma inconsistência detectada.")


# ─────────────────────────────────────────────
# PONTO DE ENTRADA
# ─────────────────────────────────────────────

def main():
    caminho = os.path.join(os.path.dirname(__file__), "..", "data", "dados.csv")

    print("\nCarregando dados de telemetria...")
    dados = carregar_dados(caminho)

    # Monta estruturas de dados
    (modulos, serie_energia, fila_alertas,
     pilha_criticos, hierarquia, matriz_energia) = montar_estruturas(dados)

    # Verifica inconsistências antes do diagnóstico
    verificar_inconsistencias(dados)

    # Exibe relatório completo
    exibir_relatorio(
        dados, modulos, serie_energia, fila_alertas,
        pilha_criticos, hierarquia, matriz_energia
    )


if __name__ == "__main__":
    main()
