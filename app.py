import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Delivery Simulation", layout="wide")

st.title("🍔 Simulación Sistema de Delivery")

# =========================
# ENTRADAS
# =========================
st.sidebar.header("⚙️ Parámetros")

lambda_rate = st.sidebar.number_input("Tasa de llegada λ (pedidos/hora)", value=30.0)
mu_prep = st.sidebar.number_input("Tasa preparación μ1 (pedidos/hora)", value=40.0)
mu_desp = st.sidebar.number_input("Tasa despacho μ2 (pedidos/hora)", value=36.0)

n_pedidos = st.sidebar.slider("Número de pedidos", 50, 500, 100)
umbral = st.sidebar.number_input("Tiempo crítico (min)", value=15.0)

np.random.seed(42)

# =========================
# VALIDACIÓN
# =========================
if lambda_rate >= mu_prep or lambda_rate >= mu_desp:
    st.error("⚠️ Sistema inestable: λ debe ser menor que μ en ambas etapas")
    st.stop()

# =========================
# FUNCIONES TEÓRICAS M/M/1
# =========================
def mm1_metrics(l, mu):
    rho = l / mu
    P0 = 1 - rho
    Lq = rho**2 / (1 - rho)
    L = rho / (1 - rho)
    Wq = Lq / l
    W = L / l
    return rho, P0, Lq, L, Wq, W

# =========================
# CÁLCULO TEÓRICO
# =========================
rho1, P01, Lq1, L1, Wq1, W1 = mm1_metrics(lambda_rate, mu_prep)
rho2, P02, Lq2, L2, Wq2, W2 = mm1_metrics(lambda_rate, mu_desp)

W_total = (W1 + W2) * 60  # en minutos

st.subheader("📊 Resultados Teóricos")

st.write("### Preparación")
st.write(f"ρ: {round(rho1,2)}, W: {round(W1*60,2)} min")

st.write("### Despacho")
st.write(f"ρ: {round(rho2,2)}, W: {round(W2*60,2)} min")

st.write(f"### ⏱️ Tiempo total promedio: {round(W_total,2)} min")

# =========================
# SIMULACIÓN
# =========================
st.subheader("🎲 Simulación de eventos")

inter_arrivals = np.random.exponential(1/lambda_rate, n_pedidos)
prep_times = np.random.exponential(1/mu_prep, n_pedidos)
desp_times = np.random.exponential(1/mu_desp, n_pedidos)

arrival = np.cumsum(inter_arrivals)

inicio_prep = np.zeros(n_pedidos)
fin_prep = np.zeros(n_pedidos)

inicio_desp = np.zeros(n_pedidos)
fin_desp = np.zeros(n_pedidos)

for i in range(n_pedidos):
    if i == 0:
        inicio_prep[i] = arrival[i]
    else:
        inicio_prep[i] = max(arrival[i], fin_prep[i-1])

    fin_prep[i] = inicio_prep[i] + prep_times[i]

    if i == 0:
        inicio_desp[i] = fin_prep[i]
    else:
        inicio_desp[i] = max(fin_prep[i], fin_desp[i-1])

    fin_desp[i] = inicio_desp[i] + desp_times[i]

espera_prep = inicio_prep - arrival
espera_desp = inicio_desp - fin_prep
tiempo_total = fin_desp - arrival

# =========================
# TABLA
# =========================
df = pd.DataFrame({
    "Pedido": range(1, n_pedidos+1),
    "Llegada": arrival,
    "Prep_inicio": inicio_prep,
    "Prep_fin": fin_prep,
    "Espera_prep": espera_prep,
    "Desp_inicio": inicio_desp,
    "Desp_fin": fin_desp,
    "Espera_desp": espera_desp,
    "Tiempo_total": tiempo_total
})

st.dataframe(df)

# =========================
# MÉTRICAS
# =========================
st.subheader("📈 Métricas simuladas")

prom_prep = np.mean(espera_prep)*60
prom_desp = np.mean(espera_desp)*60
prom_total = np.mean(tiempo_total)*60

criticos = np.mean(tiempo_total*60 > umbral) * 100

st.write(f"Espera promedio preparación: {round(prom_prep,2)} min")
st.write(f"Espera promedio despacho: {round(prom_desp,2)} min")
st.write(f"Tiempo total promedio: {round(prom_total,2)} min")
st.write(f"Pedidos críticos: {round(criticos,2)} %")

# =========================
# GRÁFICOS
# =========================
st.subheader("📊 Visualizaciones")

fig1, ax1 = plt.subplots()
ax1.hist(tiempo_total*60, bins=30)
ax1.set_xlabel("Tiempo total (min)")
st.pyplot(fig1)

fig2, ax2 = plt.subplots()
ax2.plot(espera_prep*60, label="Prep")
ax2.plot(espera_desp*60, label="Desp")
ax2.legend()
st.pyplot(fig2)

# utilización aproximada
util_prep = np.sum(prep_times) / fin_prep[-1]
util_desp = np.sum(desp_times) / fin_desp[-1]

fig3, ax3 = plt.subplots()
ax3.bar(["Preparación", "Despacho"], [util_prep, util_desp])
st.pyplot(fig3)

# =========================
# ANÁLISIS AUTOMÁTICO
# =========================
st.subheader("🧠 Diagnóstico")

if util_prep > util_desp:
    cuello = "Preparación"
else:
    cuello = "Despacho"

st.write(f"🔎 Cuello de botella: **{cuello}**")

if prom_total > umbral:
    st.error("❌ El sistema NO cumple el tiempo objetivo")
else:
    st.success("✅ El sistema cumple el tiempo objetivo")

# =========================
# RECOMENDACIÓN
# =========================
st.subheader("💡 Recomendación")

if cuello == "Preparación":
    st.write("Aumentar capacidad de cocina o personal.")
else:
    st.write("Incrementar número de repartidores.")