# Portfolio Optimization: Analytical vs. Numerical Methods

This document explains the two primary ways to find the **Global Minimum Variance Portfolio (GMVP)** weights for a set of $n$ assets.

---

## 1. The Core Problem
We aim to find the weight vector $\mathbf{w}$ that minimizes the portfolio variance $\sigma_p^2$, subject to the constraint that all capital is invested (sum of weights = 1).

**Objective Function:** $$\min_{\mathbf{w}} \frac{1}{2} \mathbf{w}^\top \Sigma \mathbf{w}$$
**Constraint:** $$\mathbf{w}^\top \mathbf{1} = 1$$

---

## 2. Comparison Matrix

| Feature | Analytical (Matrix Inverse) | Numerical (Gradient Descent) |
| :--- | :--- | :--- |
| **Logic** | Exact Algebraic Solution | Iterative "Downhill" Search |
| **Speed** | Instantaneous (Single step) | Slower (Multiple iterations) |
| **Complexity** | Simple for small $n$ | Scalable for very large $n$ |
| **Flexibility** | Rigid (No extra constraints) | Flexible (Can add $w_i > 0$, etc.) |
| **Visual Analogy** | Jumping directly to the bottom | Walking down a bowl blindfolded |

---

## 3. Method A: The Analytical Solution (The "Jump")
This method uses the **Lagrange Multiplier** to solve the system of equations where the derivative is zero.

### The Formula
$$\mathbf{w}^* = \frac{\Sigma^{-1} \mathbf{1}}{\mathbf{1}^\top \Sigma^{-1} \mathbf{1}}$$

### Step-by-Step Calculation
1. **Inverse:** Calculate the inverse of the covariance matrix $\Sigma^{-1}$.
2. **Numerator:** Multiply the inverse by a vector of ones (sums the rows).
3. **Denominator:** Sum all elements in the inverse matrix.
4. **Final Weights:** Normalize the numerator by the denominator.



---

## 4. Method B: Numerical (Projected Gradient Descent)
This method mimics how a computer "learns" the weights by following the slope of the risk surface.

### The Logic: "The Descent"
1. **Gradient Calculation:** Find the slope of the variance.
   $$\nabla f(\mathbf{w}) = \Sigma \mathbf{w}$$
2. **The Update:** Move weights in the opposite direction of the slope (towards less risk).
   $$\mathbf{w}_{temp} = \mathbf{w}_{old} - \alpha (\Sigma \mathbf{w}_{old})$$
3. **The Projection:** Since the step might take us off the "100% budget" line, we project the weights back so they sum to 1.



---

## 5. Geometric Interpretation
Imagine a 3D bowl (a Paraboloid) where the height represents **Risk (Variance)**.

* **The Valley:** The bottom of the bowl is the point of minimum risk.
* **The Constraint:** You are forced to walk along a specific line (the budget constraint).
* **The Derivative:** At the optimal point, the derivative of your movement along that line is **zero**.



---

## 6. Execution Strategy (Example Case)
Given a matrix $\Sigma = \begin{bmatrix} 4 & 2 & 1 \\ 2 & 3 & 0 \\ 1 & 0 & 2 \end{bmatrix}$:

### Recommended Order:
* **Asset 1 (High Variance):** Short Sell (**-8.3%**) to hedge correlations.
* **Asset 2 (Mid Variance):** Buy (**45.2%**).
* **Asset 3 (Low Variance):** Buy (**63.1%**) as the primary anchor.

---

## 7. Conclusion
* Use **Analytical** when you want an exact answer and have no restrictions on short-selling.
* Use **Numerical** when you have real-world constraints (like "Long Only" mandates) or a massive number of assets where inverting a matrix becomes computationally impossible.