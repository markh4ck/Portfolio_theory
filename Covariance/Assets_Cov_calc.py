import yfinance as yf
import numpy as np
import matplotlib.pyplot as plt

# ======================
# PARAMETERS
# ======================
asset_1 = "UPST"
asset_2 = "SOFI"
start = "2022-01-01"
end = "2026-01-01"

# ======================
# DOWNLOAD DATA
# ======================
data = yf.download(
    [asset_1, asset_2],
    start=start,
    end=end,
    auto_adjust=True
)["Close"]

# Ensure clean columns
data = data[[asset_1, asset_2]].dropna()

# ======================
# LOG RETURNS
# ======================
returns = np.log(data / data.shift(1)).dropna()
X = returns[asset_1]
Y = returns[asset_2]

# ======================
# MOMENTS
# ======================
EX, EY = X.mean(), Y.mean()

var_X = np.mean((X - EX) ** 2)
var_Y = np.mean((Y - EY) ** 2)
cov_XY = np.mean((X - EX) * (Y - EY))
corr_XY = cov_XY / np.sqrt(var_X * var_Y)

vol_X, vol_Y = np.sqrt(var_X), np.sqrt(var_Y)

# ======================
# GEOMETRIC REPRESENTATION
# ======================
theta = np.arccos(np.clip(corr_XY, -1.0, 1.0))

v1 = np.array([vol_X, 0.0])
v2 = np.array([
    vol_Y * np.cos(theta),
    vol_Y * np.sin(theta)
])

# ======================
# DASHBOARD
# ======================
fig, axs = plt.subplots(2, 2, figsize=(16, 10))

# --- Prices
data.plot(ax=axs[0, 0])
axs[0, 0].set_title("Adjusted Prices")

# --- Returns
returns.plot(ax=axs[0, 1])
axs[0, 1].set_title("Log Returns")

# --- Scatter
axs[1, 0].scatter(X, Y, alpha=0.5)
axs[1, 0].axhline(0, linewidth=0.8)
axs[1, 0].axvline(0, linewidth=0.8)
axs[1, 0].set_title("Returns Scatter (Covariance)")
axs[1, 0].set_xlabel(asset_1)
axs[1, 0].set_ylabel(asset_2)

# --- Vector geometry panel
ax = axs[1, 1]

scale = max(vol_X, vol_Y) * 0.05

ax.arrow(0, 0, v1[0], v1[1],
         head_width=scale,
         length_includes_head=True)
ax.arrow(0, 0, v2[0], v2[1],
         head_width=scale,
         length_includes_head=True)

ax.text(v1[0] * 1.05, v1[1], asset_1)
ax.text(v2[0] * 1.05, v2[1] * 1.05, asset_2)

ax.set_aspect("equal")
ax.set_title("Assets as Vectors in $L^2(\\Omega)$")
ax.set_xlabel("Risk dimension 1")
ax.set_ylabel("Risk dimension 2")
ax.grid(True)

# ----------------------
# NUMERIC STATS OVERLAY
# ----------------------
stats_text = f"""
PORTFOLIO STATISTICS
====================

{asset_1}
--------------------
Expected Return : {EX:.6f}
Variance        : {var_X:.6f}
Volatility      : {vol_X:.6f}

{asset_2}
--------------------
Expected Return : {EY:.6f}
Variance        : {var_Y:.6f}
Volatility      : {vol_Y:.6f}

JOINT METRICS
--------------------
Covariance      : {cov_XY:.6f}
Correlation     : {corr_XY:.4f}
"""

ax.text(
    0.02, 0.98,
    stats_text,
    fontsize=10,
    verticalalignment="top",
    family="monospace",
    transform=ax.transAxes
)

plt.tight_layout()
plt.show()
