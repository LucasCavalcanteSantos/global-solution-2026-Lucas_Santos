# 🛰️ Sistema de Monitoramento — Estação Orbital ALPHA-7

**Global Solution 2026 — FIAP — Sistemas de Informação**

---

## 👤 Integrante

| Nome | RM |
|------|-----|
| Lucas Davi Santos | RM98799 |

---

## 📌 Resumo do Problema

A Estação Orbital ALPHA-7 opera em órbita baixa da Terra e enfrenta uma crise operacional simultânea: falha no módulo de comunicação, queda acelerada da reserva energética (22%) e níveis de radiação acima do limiar seguro. O sistema recebe dados de telemetria em tempo real, identifica situações críticas, gera alertas automáticos priorizados e fornece recomendações técnicas para manter a tripulação segura.

---

## 🗄️ Estruturas de Dados Utilizadas

| Estrutura | Uso no projeto |
|-----------|---------------|
| **Dicionário** | Acesso rápido ao status de cada módulo pelo nome (`modulos["comunicacao"]`) |
| **Lista** | Série temporal de leituras de energia por horário |
| **Fila (deque)** | Alertas pendentes do log em ordem de chegada (FIFO) |
| **Pilha (list)** | Últimos eventos críticos analisados (LIFO — topo = mais recente) |
| **Dicionário aninhado** | Hierarquia da missão (energia → solar/reserva; habitat → temperatura/comunicação) |
| **Matriz (lista de listas)** | Leituras de energia: linhas = horários, colunas = [geração, consumo, reserva] |

---

## 🔀 Regras Lógicas Principais

**Expressão booleana do diagnóstico:**

```
CRITICO = (NOT comunicacao AND reserva < 30)
        OR (NOT suporte_vida)
        OR (radiacao > 5.0)

ALERTA  = (reserva < 50)
        OR (NOT comunicacao)
        OR (radiacao > 2.5)
        OR (consumo > geracao AND reserva < 60)
```

- **Regra 1 (AND):** Sem comunicação E reserva crítica → estado CRÍTICO
- **Regra 2 (OR):** Reserva baixa OU radiação elevada → estado ALERTA
- **Regra 3 (NOT):** Módulo de suporte à vida desligado → emergência máxima

---

## 📈 Técnica de Previsão

**Regressão Linear Simples** implementada manualmente (sem bibliotecas externas).

- **Variável analisada:** Reserva energética (%) ao longo de 6 ciclos horários
- **Dados usados:** `[82, 80, 72, 58, 38, 22]` (06:00 a 21:00)
- **Resultado:** `y = 90.1 + (-12.57) * x`
- **Previsão para o próximo ciclo:** **14.7%**
- **Decisão gerada:** Reserva prevista crítica → iniciar desligamento emergencial imediato

---

## ▶️ Como Executar

```bash
# Clone o repositório
git clone <url-do-repositorio>
cd projeto

# Execute o sistema
python src/sistema.py
```

Não são necessárias bibliotecas externas além da biblioteca padrão do Python.

---

## 📥 Exemplo de Entrada

```
modulo,status
suporte_vida,1
comunicacao,0        ← inconsistência: módulo offline
energia,1

horario,geracao_kWh,consumo_kWh,reserva_pct
21:00,5,72,22        ← geração muito abaixo do consumo
```

## 📤 Exemplo de Saída

```
DIAGNÓSTICO GERAL: 🔴 CRITICO

🔴 [CRITICO] Módulo de comunicação OFFLINE
   ➤ Acionar protocolo de emergência (freq. 243 MHz)

🔴 [CRITICO] Reserva energética em 22.0% — risco de apagão
   ➤ Desligar laboratório e sistemas não essenciais

PREVISÃO para o próximo ciclo: 14.7%
⚠️ DECISÃO: Iniciar desligamento emergencial.
```

---

## 💡 Recomendações Geradas

1. **[CRÍTICO]** Acionar protocolo de comunicação de emergência (freq. 243 MHz)
2. **[CRÍTICO]** Desligar laboratório, aquecedores não essenciais — manter somente suporte à vida
3. **[ALERTA]** Redirecionar painéis solares para maximizar geração
4. **[ALERTA]** Limitar atividades externas — monitorar dosimetria de radiação

---

## 📝 Conclusões e Aprendizados

O projeto demonstrou como estruturas de dados fundamentais (listas, filas, pilhas, dicionários e matrizes) resolvem problemas reais de organização e priorização de informações críticas. A regressão linear simples implementada manualmente reforçou o entendimento do raciocínio matemático por trás de previsões — sem depender de bibliotecas prontas. O cenário de estação orbital tornou concreto o impacto de decisões computacionais em situações de risco humano real.
