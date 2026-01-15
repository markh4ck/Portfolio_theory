import yfinance as yf
import pandas as pd
import os

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def bloomberg_print(title, data):
    print(f"\033[1;33m{title}\033[0m")
    print("-" * 60)
    print(f"\033[1;32m{data}\033[0m")
    print("-" * 60 + "\n")

clear_screen()
print("\033[1;34m RISK SUBSPACE ANALYSIS\033[0m")
print("=" * 60)

t1 = input("ASSET X1 (ASSET REFERENCE): ").strip().upper()
t2 = input("ASSET X2 (ASSET to e2): ").strip().upper()

try:
    print(f"\n> Extrayendo series temporales para {t1} y {t2}...")
    
    # Descargamos con auto_adjust=True para evitar el FutureWarning
    data = yf.download([t1, t2], period="1y", progress=False, auto_adjust=True)
    
    if data.empty:
        raise ValueError("Servidor de Yahoo no devolvió datos. Revisa conexión o tickers.")

    prices = data['Close'] 
    
    # Cálculo de retornos limpio
    returns = prices.pct_change().dropna()

    # 2. ÁLGEBRA LINEAL APLICADA (Gram-Schmidt manual)
    var_1 = returns[t1].var()
    var_2 = returns[t2].var()
    cov_12 = returns[t1].cov(returns[t2])
    corr_12 = returns[t1].corr(returns[t2])

    # Proyección de B sobre A (Beta)
    beta = cov_12 / var_1
    
    # Componente Ortogonal (Alpha) -> Lo que queda fuera del subespacio de A
    # e2 = X2 - (Beta * X1)
    alpha_returns = returns[t2] - (beta * returns[t1])
    var_alpha = alpha_returns.var()

    # 3. INTERFAZ DE SALIDA
    clear_screen()
    print(f"\033[1;34mTERMINAL ANALYTICS | {t1} vs {t2}\033[0m")
    print("=" * 60)

    sigma_orig = f"[[{var_1:.8f}, {cov_12:.8f}],\n [{cov_12:.8f}, {var_2:.8f}]]"
    bloomberg_print("MATRIZ DE COVARIANZA ORIGINAL (Σ)", sigma_orig)

    # El resultado de Gram-Schmidt: Covarianza aniquilada (0)
    sigma_gs = f"[[{var_1:.8f}, 0.00000000],\n [0.00000000, {var_alpha:.8f}]]"
    bloomberg_print("MATRIZ ORTOGONALIZADA (Σ*) - RISK CLEANED", sigma_gs)

    # 4. ESTRATEGIA DE CARTERA NEUTRAL
    print("\033[1;33mESTRATEGIA: EXTRACCIÓN DE ALPHA PURO\033[0m")
    print("-" * 60)
    print(f"Para eliminar la influencia de {t1} sobre {t2}:")
    print(f" > POSICIÓN LARGA: 1.00 unidad de {t2}")
    print(f" > POSICIÓN CORTA: {beta:.4f} unidades de {t1}")
    print("-" * 60)
    print(f"CORRELACIÓN RESIDUAL: 0.0000")
    print(f"VOLATILIDAD ALPHA (Varianza): {var_alpha:.8f}")
    print("=" * 60)

except Exception as e:
    print(f"\n\033[1;31m[ERROR]: {e}\033[0m")