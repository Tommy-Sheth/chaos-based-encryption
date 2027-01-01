# Mathematical background

## Discrete dynamical systems

A map $f: M \to M$ generates the orbit $x_{n+1} = f(x_n)$. A fixed point satisfies $x^* = f(x^*)$; linearising, $\delta_{n+1} \approx f'(x^*)\,\delta_n$, so it is stable if $|f'(x^*)|<1$. A period-$p$ orbit is a fixed point of $f^p$, with multiplier $\prod_{i} f'(x_i)$. In $d$ dimensions the condition is that all eigenvalues of the Jacobian lie inside the unit circle.

## Logistic map

$f(x) = rx(1-x)$, $x\in[0,1]$, $0\le r\le 4$.

* Fixed points: $0$ (stable for $r<1$) and $1-1/r$, where $f' = 2-r$ (stable for $1<r<3$).
* At $r=3$ the multiplier passes through $-1$: period doubling. The 2-cycle is stable up to $r = 1+\sqrt6$.
* The doublings accumulate at $r_\infty \approx 3.5699456$. Spacings shrink by Feigenbaum's constant $\delta = 4.6692016\ldots$, which is universal for maps with a quadratic maximum.
* Above $r_\infty$, chaotic parameters are interleaved with periodic windows (period 3 opens at $r = 1+\sqrt8$).
* At $r=4$ the substitution $x=\sin^2\theta$ gives $\theta_{n+1}=2\theta_n$, so $x_n = \sin^2(2^n\theta_0)$, $\lambda=\ln 2$, and the invariant density is $\rho(x) = 1/(\pi\sqrt{x(1-x)})$.

Note $f(x)=f(1-x)$: two initial conditions share every later state.

## Tent maps

The skew tent map $T_p(x) = x/p$ for $x<p$, $(1-x)/(1-p)$ otherwise, stretches each branch onto the whole interval. Lebesgue measure is invariant, because the preimage of an interval of length $\ell$ has length $p\ell+(1-p)\ell=\ell$. By the ergodic theorem
$$\lambda = \int_0^1 \ln|T_p'(x)|\,dx = -p\ln p - (1-p)\ln(1-p).$$

## Henon map

$x_{n+1} = 1 - a x_n^2 + y_n$, $y_{n+1} = b x_n$. The Jacobian determinant is $-b$, so areas shrink by $|b|$ every step and $\lambda_1+\lambda_2 = \ln|b|$. At $a=1.4$, $b=0.3$ the attractor is a fractal with dimension near 1.2.

## Lorenz system

$\dot x = \sigma(y-x)$, $\dot y = x(\rho - z) - y$, $\dot z = xy - \beta z$.

* $\nabla\cdot F = -(\sigma+1+\beta)$: phase volume contracts uniformly, and the three exponents sum to this value.
* The origin loses stability at $\rho=1$ (pitchfork), creating $C_\pm = (\pm\sqrt{\beta(\rho-1)}, \pm\sqrt{\beta(\rho-1)}, \rho-1)$.
* $C_\pm$ lose stability in a subcritical Hopf bifurcation at $\rho_H = \sigma(\sigma+\beta+3)/(\sigma-\beta-1) = 470/19$.
* At $\sigma=10$, $\beta=8/3$, $\rho=28$ the exponents are about $(0.906, 0, -14.57)$. Tucker proved that the attractor exists.

## Arnold cat map

$A = \begin{pmatrix}1&1\\1&2\end{pmatrix}$ acting on the torus has $\det A=1$ and $\lambda = \ln\frac{3+\sqrt5}{2}$. On an $N\times N$ grid it permutes finitely many points, so it is periodic, with period at most $3N$.

## Lyapunov exponents

For a map, $\lambda = \lim_{n\to\infty}\frac1n\sum_{i<n}\ln|f'(x_i)|$. In several dimensions the spectrum is obtained by evolving tangent vectors and re-orthogonalising them with a QR factorisation at each step (Benettin et al.). A positive $\lambda$ means a separation $\delta_0$ grows like $\delta_0 e^{\lambda n}$ until it reaches the size of the attractor, after about $\ln(\Delta/\delta_0)/\lambda$ steps.

## Three different things

| | What it is | What it requires |
|---|---|---|
| Chaos | A property of a dynamical system over the reals: bounded, aperiodic, sensitive to initial conditions, mixing | Infinitely precise states |
| Pseudorandom generation | A deterministic algorithm whose output passes statistical tests | Long period, good distribution |
| Cryptographic security | No efficient adversary who knows the algorithm can predict output or distinguish it from random without the key | A hardness argument or long public cryptanalysis |

Chaos does not imply the third. Sensitivity to initial conditions describes how errors grow going forward. An attacker works with observed output, and expansion forwards means contraction backwards, which is exactly what the attack in `experiments/07_attacks.ipynb` uses.
