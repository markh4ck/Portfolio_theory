import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.widgets import Button

# --- INPUT DE USUARIO ---
def get_covariance_matrix():
    while True:
        try:
            print("\nPlease enter your 3x3 covariance matrix (each row separated by space, rows by semicolon):")
            print("Example: 4 2 1; 2 3 0; 1 0 2")
            matrix_str = input("Your matrix: ")
            
            rows = matrix_str.split(';')
            matrix_list = []
            for row in rows:
                matrix_list.append(list(map(float, row.strip().split())))
            
            sigma = np.array(matrix_list)
            
            if sigma.shape == (3, 3) and np.allclose(sigma, sigma.T) and np.all(np.linalg.eigvals(sigma) > 0):
                return sigma
            else:
                print("Invalid matrix. Must be 3x3, symmetric, and positive definite.")
        except Exception as e:
            print(f"Error parsing input: {e}. Please try again.")

sigma = get_covariance_matrix()

# --- CÁLCULO ANALÍTICO (Solución Markowitz) ---
inv_sigma = np.linalg.inv(sigma)
ones = np.ones(3)
w_analytical = (inv_sigma @ ones) / (ones.T @ inv_sigma @ ones)
min_variance_analytical = w_analytical.T @ sigma @ w_analytical

# --- MOTOR NUMÉRICO (Projected Gradient Descent) ---
w_history = []
w_curr = np.array([1/3, 1/3, 1/3]) # Start with equal weights
learning_rate = 0.03
iterations = 150 # More iterations for smoother descent

for i in range(iterations):
    w_history.append(w_curr.copy())
    grad = 2 * (sigma @ w_curr)
    w_temp = w_curr - learning_rate * grad
    w_curr = w_temp + (1 - np.sum(w_temp)) / 3 # Projection to sum to 1

# --- VISUALIZACIÓN ---
plt.style.use('dark_background')
fig = plt.figure(figsize=(18, 9))

# Panel 1: Superficie de Riesgo 3D y Descenso del Gradiente
ax1 = fig.add_subplot(131, projection='3d')
ax1.set_title("RISK SURFACE (3D) & GRADIENT DESCENT", color='cyan', loc='left')

# Calcular la superficie de varianza
w1_grid = np.linspace(-0.5, 1.5, 50)
w2_grid = np.linspace(-0.5, 1.5, 50)
W1, W2 = np.meshgrid(w1_grid, w2_grid)
VAR = np.zeros(W1.shape)

for i in range(W1.shape[0]):
    for j in range(W1.shape[1]):
        w = np.array([W1[i,j], W2[i,j], 1 - W1[i,j] - W2[i,j]])
        if np.sum(w) == 1: # Solo calcular si los pesos suman 1 (en el plano)
            VAR[i,j] = w.T @ sigma @ w
        else:
            VAR[i,j] = np.nan # Evitar puntos fuera del plano de los pesos

# Plotear la superficie de riesgo
ax1.plot_surface(W1, W2, VAR, cmap='viridis', alpha=0.7, rstride=1, cstride=1)

# Panel 2: Comparativa de Pesos
ax2 = fig.add_subplot(132)
ax2.set_title("PORTFOLIO WEIGHTS DYNAMICS", color='cyan', loc='left')

# Panel 3: Estrategia de Ejecución y Detalles
ax3 = fig.add_subplot(133)
ax3.set_title("ORDER EXECUTION & STATS", color='cyan', loc='left')
ax3.set_axis_off()

# Variables para la animación
current_frame_idx = 0

def update(frame):
    global current_frame_idx
    current_frame_idx = frame

    # --- PANEL 1: Descenso en la Superficie ---
    ax1.clear()
    ax1.plot_surface(W1, W2, VAR, cmap='viridis', alpha=0.7, rstride=1, cstride=1)
    
    # Ruta del descenso
    h = np.array(w_history[:frame+1])
    h_var = np.array([w.T @ sigma @ w for w in w_history[:frame+1]])
    ax1.plot(h[:,0], h[:,1], h_var, color='red', marker='o', markersize=4, lw=2, label='Gradient Path')
    
    # Punto actual
    current_w = w_history[frame]
    current_var = current_w.T @ sigma @ current_w
    ax1.scatter(current_w[0], current_w[1], current_var, color='lime', s=150, label='Current W', edgecolors='white', zorder=10)
    
    # Punto objetivo (Analítico)
    ax1.scatter(w_analytical[0], w_analytical[1], min_variance_analytical, color='yellow', s=200, marker='*', label='Analytical Min', edgecolors='white', zorder=10)

    ax1.set_xlabel('Weight Asset 1 (W1)', color='gray')
    ax1.set_ylabel('Weight Asset 2 (W2)', color='gray')
    ax1.set_zlabel('Portfolio Variance', color='gray')
    ax1.view_init(elev=20, azim=frame * 0.5) # Rotación para mejor vista
    ax1.legend(loc='lower right', fontsize=8)


    # --- PANEL 2: Comparativa de Pesos (Barras) ---
    ax2.clear()
    assets_labels = ['ASSET_1', 'ASSET_2', 'ASSET_3']
    
    # Pesos actuales del descenso (azul claro)
    ax2.bar(assets_labels, w_history[frame], color='#00FFFF', alpha=0.7, label='Current Iteration')
    
    # Pesos objetivo (Analíticos, línea amarilla)
    ax2.plot(assets_labels, w_analytical, color='yellow', linestyle='--', marker='o', label='Analytical Target')
    
    ax2.set_ylim([np.min(w_analytical)-0.1, np.max(w_analytical)+0.1])
    ax2.axhline(0, color='white', linewidth=0.5)
    ax2.grid(axis='y', color='#222222', linestyle='--')
    ax2.legend()
    ax2.set_title(f"WEIGHTS (ITERATION {frame})", color='lime', loc='left', fontsize=10)
    
    # --- PANEL 3: Estrategia y Estadísticas ---
    ax3.clear()
    ax3.set_axis_off()
    ax3.set_title("EXECUTION & PERFORMANCE", color='lime', loc='left', fontsize=10)
    
    # Determinar acción para cada activo
    action1 = "SELL SHORT" if w_history[frame][0] < -0.01 else "BUY" if w_history[frame][0] > 0.01 else "HOLD"
    action2 = "SELL SHORT" if w_history[frame][1] < -0.01 else "BUY" if w_history[frame][1] > 0.01 else "HOLD"
    action3 = "SELL SHORT" if w_history[frame][2] < -0.01 else "BUY" if w_history[frame][2] > 0.01 else "HOLD"
    
    # Calcular varianza actual
    current_portfolio_variance = w_history[frame].T @ sigma @ w_history[frame]

    strategy_info = (
        f"--- CURRENT ORDER --- ({frame}/{iterations-1} STEPS)\n\n"
        f"ASSET_1: {action1} {abs(w_history[frame][0]*100):.2f}%\n"
        f"ASSET_2: {action2} {abs(w_history[frame][1]*100):.2f}%\n"
        f"ASSET_3: {action3} {abs(w_history[frame][2]*100):.2f}%\n\n"
        f"-----------------------\n"
        f"CURRENT PORTFOLIO VAR: {current_portfolio_variance:.4f}\n"
        f"TARGET PORTFOLIO VAR:  {min_variance_analytical:.4f}\n\n"
        f"DIFFERENCE: {abs(current_portfolio_variance - min_variance_analytical):.6f}\n"
        f"-----------------------\n"
        f"STATUS: {'CONVERGED' if frame == iterations-1 else 'OPTIMIZING'}"
    )
    ax3.text(0.1, 0.5, strategy_info, family='monospace', color='white', 
             verticalalignment='center', bbox=dict(boxstyle="square,pad=0.5", fc="#111111", ec="lime", lw=1))

ani = FuncAnimation(fig, update, frames=iterations, interval=70, repeat=False) # repeat=False para que pare al final

# Botón para reiniciar la animación
def reset_animation(event):
    global w_history, w_curr, current_frame_idx, sigma
    sigma = get_covariance_matrix() # Pedir nueva matriz al reiniciar
    
    # Recalcular todo con la nueva sigma
    inv_sigma_new = np.linalg.inv(sigma)
    w_analytical_new = (inv_sigma_new @ ones) / (ones.T @ inv_sigma_new @ ones)
    global w_analytical, min_variance_analytical
    w_analytical = w_analytical_new
    min_variance_analytical = w_analytical_new.T @ sigma @ w_analytical_new

    w_history = []
    w_curr = np.array([1/3, 1/3, 1/3])
    for i in range(iterations):
        w_history.append(w_curr.copy())
        grad = 2 * (sigma @ w_curr)
        w_temp = w_curr - learning_rate * grad
        w_curr = w_temp + (1 - np.sum(w_temp)) / 3
    
    current_frame_idx = 0
    ani.new_saved_frames = iterations # Actualizar los frames de la animación
    ani.event_source.stop() # Detener animación actual
    ani.event_source.start() # Iniciar nueva animación
    
ax_reset = plt.axes([0.8, 0.02, 0.1, 0.04]) # Posición del botón
b_reset = Button(ax_reset, 'RESTART', color='red', hovercolor='darkred')
b_reset.on_clicked(reset_animation)

plt.tight_layout()
plt.show()