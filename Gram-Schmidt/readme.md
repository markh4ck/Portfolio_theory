# Alpha Extraction & Orthogonalization

This terminal-based tool applies **Gram-Schmidt Orthogonalization** to financial time series. It allows a user to decouple two correlated assets, isolating the "Pure Alpha" (idiosyncratic risk) by hedging out the "Beta" (market/reference risk).

---

## 1. Mathematical Framework: Assets as Vectors

In this analysis, we treat each asset return series as a vector in a Hilbert Space $L^2(\Omega, P)$. Within this space, the statistical properties of the assets are defined by their geometric relationships.

### Geometric Definitions
* **The Inner Product (Covariance):** $$\langle X_1, X_2 \rangle = \mathbb{E}[(X_1 - \mu_1)(X_2 - \mu_2)]$$
* **The Norm (Volatility):** $$\|X\| = \sqrt{\langle X, X \rangle} = \sigma_x$$
* **The Angle (Correlation):** $$\cos(\theta) = \frac{\langle X_1, X_2 \rangle}{\|X_1\| \|X_2\|} = \rho_{12}$$



---

## 2. The Gram-Schmidt Process (Alpha Extraction)

To isolate the unique risk of Asset $X_2$ from the influence of Asset $X_1$, we perform a projection.

### Step 1: Calculate the Beta ($\beta$)
Beta is the scalar value that determines the projection of $X_2$ onto the subspace spanned by $X_1$:
$$\beta = \frac{\langle X_1, X_2 \rangle}{\|X_1\|^2} = \frac{\text{Cov}(X_1, X_2)}{\text{Var}(X_1)}$$

### Step 2: The Orthogonal Decomposition
We decompose $X_2$ into two orthogonal components:
$$X_2 = \hat{X}_2 + \epsilon$$
Where:
* **$\hat{X}_2 = \beta X_1$**: The systematic component (Beta).
* **$\epsilon = X_2 - \beta X_1$**: The idiosyncratic component (**Pure Alpha**).



---

## 3. Transformation of the Covariance Matrix

The power of this method lies in "cleaning" the risk matrix. By replacing $X_2$ with $\epsilon$ in our portfolio, we transform the original covariance matrix $\Sigma$ into an orthogonal matrix $\Sigma^*$.

**Original Matrix ($\Sigma$):**
$$\begin{bmatrix} \|X_1\|^2 & \langle X_1, X_2 \rangle \\ \langle X_1, X_2 \rangle & \|X_2\|^2 \end{bmatrix} \rightarrow \text{Correlated}$$

**Orthogonalized Matrix ($\Sigma^*$):**
$$\begin{bmatrix} \|X_1\|^2 & 0 \\ 0 & \|\epsilon\|^2 \end{bmatrix} \rightarrow \text{Risk-Neutral}$$

[Image comparing a non-diagonal covariance matrix with a diagonalized one]

---

## 4. Execution Strategy: Market Neutrality

To implement this in a real-world trading scenario, the tool outputs a specific execution instruction:

| Position | Asset | Weight | Role |
| :--- | :--- | :--- | :--- |
| **Long** | $X_2$ | $+1.00$ | Capture idiosyncratic Alpha. |
| **Short** | $X_1$ | $-\beta$ | Neutralize systematic Beta. |

**Final Portfolio Variance:**
$$\sigma_{portfolio}^2 = \|\epsilon\|^2$$
The resulting portfolio is mathematically immune to the movements of the reference asset $X_1$.

---

## 5. Usage in the Terminal

1.  **Input:** Enter Ticker $X_1$ (The Market/Reference) and Ticker $X_2$ (The Target).
2.  **Analysis:** The system downloads 1 year of data, calculates log returns, and performs the projection.
3.  **Output:** Displays the original vs. cleaned covariance matrices and the exact hedge ratio ($\beta$).