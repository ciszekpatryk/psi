import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import sympy as sp

# --- 1. Dane wejściowe ---
wzor = input("Wzór funkcji (np. x^2 - 10*cos(2*pi*x) + x/5): ").replace("^", "**")
a, b = map(float, input("Dziedzina [a b] (np. -5 5): ").split())
typ = input("Ekstremum (min / max): ").strip().lower()
algo = input("Algorytm (hc / sa): ").strip().lower()
chlodzenie = input("Chłodzenie (geo / lin): ").strip().lower() if algo == "sa" else ""

# Parsowanie funkcji z tekstu
x_sym = sp.Symbol("x")
f = sp.lambdify(x_sym, sp.sympify(wzor), "numpy")
znak = 1 if typ == "min" else -1  # zawsze minimalizujemy: znak * f(x)

# --- 2. Algorytmy ---
curr_x = np.random.uniform(a, b)
best_x = curr_x
historia = [(curr_x, best_x)]

if algo == "hc":
    krok = (b - a) * 0.01
    for _ in range(300):
        sasiedzi = [np.clip(curr_x - krok, a, b), np.clip(curr_x + krok, a, b)]
        next_x = min(sasiedzi, key=lambda x: znak * f(x))
        if znak * f(next_x) < znak * f(curr_x):
            curr_x = best_x = next_x
            historia.append((curr_x, best_x))
        else:
            break
else:
    T0, kroki = 100.0, 200
    T = T0
    for _ in range(kroki):
        # Przy wyższej T większy zasięg skoku, przy niskiej bliżej lokalnego sąsiedztwa
        zasieg = (b - a) * (0.4 * (T / T0) + 0.02)
        next_x = np.clip(curr_x + np.random.uniform(-zasieg, zasieg), a, b)
        delta = znak * (f(next_x) - f(curr_x))

        if delta < 0 or (T > 1e-9 and np.random.rand() < np.exp(-delta / T)):
            curr_x = next_x
            if znak * f(curr_x) < znak * f(best_x):
                best_x = curr_x

        historia.append((curr_x, best_x))
        T = T * 0.96 if chlodzenie == "geo" else max(0.0, T - T0 / kroki)

print(f"\nZnalezione {typ}: x = {best_x:.5f}, y = {f(best_x):.5f}")

# --- 3. Animacja ---
xs = np.linspace(a, b, 500)
ys = [f(val) for val in xs]

fig, ax = plt.subplots()
ax.plot(xs, ys, label=f"y = {wzor}")
punkt_curr, = ax.plot([], [], "ro", label="Aktualny stan")
punkt_best, = ax.plot([], [], "go", markersize=8, label="Najlepszy stan")
ax.legend()
ax.grid(True)

def update(i):
    cx, bx = historia[i]
    punkt_curr.set_data([cx], [f(cx)])
    punkt_best.set_data([bx], [f(bx)])
    ax.set_title(f"Krok {i}/{len(historia)-1} | Najlepsze: x={bx:.3f}, y={f(bx):.3f}")
    return punkt_curr, punkt_best

ani = FuncAnimation(fig, update, frames=len(historia), interval=50, repeat=False)
plt.show()