import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import quad, solve_ivp


# parameters from da paperr.
A0 = 0.5
M0 = 0.4
N0 = 0.5


def bump(r):
    """The bump function g(r) from equation (6)."""
    if not (M0 < r < N0):
        return 0.0
    return np.exp(1.0 / (r - N0) - 1.0 / (r - M0))


NORMALISING_INTEGRAL = quad(bump, M0, N0)[0]


def rho(d):
    distance_rounded = round(float(d), 12)
    if distance_rounded <= M0:
            return 1.0
    if distance_rounded >= N0:
        return 0.0
    integral = quad(bump, distance_rounded, N0)[0]
    return integral / NORMALISING_INTEGRAL


def vector_field(t,state):
    """
    Spun vector field (8).

    We use R = sqrt(y^2 + z^2) and
        lambda = sqrt((x-a0)^2 + (R-a0)^2),
    the distance from the centre of the generating circle in the
    (x,R)-plane. Thus c1 = (5/2)*lambda, as in (9).

    This is the coordinate-consistent form of c1 for equation (8).
    """
    x, y, z = state
    R = np.hypot(y, z)

    lam = np.hypot(x - A0, R - A0) # computes the hypotenuse :)
    cutoff = rho(lam)
    c1 = 2.5 * lam

    dx = cutoff * (R - A0)
    dy = cutoff * (A0 - x) * (y / R) - cutoff * c1 * z
    dz = cutoff * (A0 - x) * (z / R) + cutoff * c1 * y

    return np.array([dx, dy, dz])


def integrate_torus_knot(p, q, points_per_turn=1200):
    """
    Obtain the oribit from the initial point determined by (p,q) as described in da paper
    """

    r = A0 - 2.0 * p / (5.0 * q * np.sqrt(2.0))
    initial_state = np.array([r, r, 0.0])

    t_end = 2.0 * np.pi * q
    number_of_points = max(2000, points_per_turn * q)
    times = np.linspace(0.0, t_end, number_of_points)

    solution = solve_ivp(
        vector_field,
        (0.0, t_end),
        initial_state,
        method="DOP853",
        t_eval=times,
        rtol=1e-11,
        atol=1e-12,
        max_step=2.0 * np.pi / 100.0,
    )

    trajectory = solution.y.T # Transpose the solutions -> each row represents a point in R^3
    return p, q, initial_state, solution.t, trajectory


def plot_knot(p, q, trajectory):
    fig = plt.figure(figsize=(9, 7))
    ax = fig.add_subplot(111, projection="3d")

    x, y, z = trajectory.T
    # Axis limits
    ax.set_xlim(2.5, 3.5)
    ax.set_xticks(np.arange(2.5, 3.5, 0.2))
    ax.set_box_aspect((2, 1, 1))

    # Adjust viewing angle
    ax.plot(x, y, z, linewidth=1.25, color="tab:blue")

    ax.set_title(
        rf"Numerically integrated torus knot $T({p},{q})$"
    )
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_zlabel("z")
    ax.legend()

    # Equal scale on all three coordinate axes.
    mins = trajectory.min(axis=0)
    maxs = trajectory.max(axis=0)
    centre = 0.5 * (mins + maxs)
    radius = 0.5 * np.max(maxs - mins)
    radius = max(radius, 1e-6)
    ax.set_ylim(centre[1] - radius, centre[1] + radius)
    ax.set_zlim(centre[2] - radius, centre[2] + radius)
    ax.set_box_aspect((1, 1, 1))

    plt.tight_layout()

    # Calculate the invariant torus radius
    x, y, z = trajectory.T

    R0 = np.sqrt(y[0]**2 + z[0]**2)
    lam = np.sqrt((x[0] - A0)**2 + (R0 - A0)**2)

    # Parametrise the torus
    u = np.linspace(0, 2*np.pi, 60)
    v = np.linspace(0, 2*np.pi, 100)

    U, V = np.meshgrid(u, v)

    X = A0 + lam * np.cos(U)
    R = A0 + lam * np.sin(U)

    Y = R * np.cos(V)
    Z = R * np.sin(V)

    # Plot translucent torus
    ax.plot_surface(
        X, Y, Z,
        color="red",
        alpha=0.25,
        edgecolor="none",
        shade=True
    )

    # Plot the knot on top
    ax.plot(x, y, z, linewidth=5, color="tab:blue")

    plt.show()

    


if __name__ == "__main__":
    p, q, initial_state, times, trajectory = integrate_torus_knot(2,3, 1200)
    plot_knot(p, q, trajectory)
