
import numpy as np
import matplotlib.pyplot as plt
from pyknotid.spacecurves import Knot

from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from scipy.sparse import coo_matrix

# from pyknotid.catalogue.getdb import download_database
# download_database()


# ============================================================
# 1. Lorenz system
# ============================================================

SIGMA = 10.0
RHO = 28.0
BETA = 8.0 / 3.0

SECTION_Z = 25.0
N_RETURNS = 25 # 8 is nice

def lorenz(t, u):
    x, y, z = u

    return np.array([
        SIGMA * (y - x),
        x * (RHO - z) - y,
        x * y - BETA * z
    ])


def lorenz_jacobian(u):
    x, y, z = u

    return np.array([
        [-SIGMA, SIGMA, 0.0],
        [RHO - z, -1.0, -x],
        [y, x, -BETA]
    ])


# ============================================================
# 2. Poincare section: z = 25, upward crossings
# ============================================================

def section_event(t, u):
    return u[2] - SECTION_Z


section_event.direction = 1
section_event.terminal = False


# ============================================================
# 3. Generate a long trajectory and find near recurrences
# ============================================================

def find_candidates(
    duration=1000.0,
    transient=100.0,
    n=N_RETURNS,
    number_of_candidates=3
):
    print("Generating a long Lorenz trajectory...")

    initial_condition = np.array([1.0, 1.0, 1.0])

    sol = solve_ivp(
        lorenz,
        (0.0, duration),
        initial_condition,
        method="DOP853",
        rtol=1e-9,
        atol=1e-11,
        max_step=0.05,
        dense_output=True,
        events=section_event
    )

    times = sol.t_events[0]
    states = sol.y_events[0]

    # Only use crossings after the transient.
    indices = np.arange(len(times) - n)
    indices = indices[times[indices] > transient]

    if len(indices) == 0:
        raise RuntimeError("Not enough section crossings.")

    # Compare each crossing with the crossing n returns later.
    distances = np.linalg.norm(
        states[indices + n, :2] - states[indices, :2],
        axis=1
    )

    order = np.argsort(distances)

    candidates = []

    for j in order[:number_of_candidates]:
        i = indices[j]

        t_start = times[i]
        t_end = times[i + n]

        candidates.append({
            "score": distances[j],
            "t_start": t_start,
            "period_guess": t_end - t_start
        })

    print("Best recurrence errors:")

    for c in candidates:
        print(
            f"  error = {c['score']:.6e}, "
            f"period guess = {c['period_guess']:.6f}"
        )

    return sol, candidates


# ============================================================
# 4. Variational equations for multiple shooting
# ============================================================

def augmented_system(t, w):
    """
    Integrates both:
        u' = F(u)
        M' = DF(u) M

    M is the derivative of the flow with respect to
    its initial condition.
    """

    u = w[:3]
    M = w[3:].reshape(3, 3)

    du = lorenz(t, u)
    dM = lorenz_jacobian(u) @ M

    return np.concatenate([du, dM.ravel()])


# ============================================================
# 5. Multiple shooting solver
# ============================================================

def refine_periodic_orbit(long_solution, candidate, n=N_RETURNS):

    K = n

    T_guess = candidate["period_guess"]
    t_start = candidate["t_start"]

    # Initial shooting points sampled from the long trajectory.
    nodes = np.array([
        long_solution.sol(t_start + j * T_guess / K)
        for j in range(K)
    ])

    # Phase condition: fix the orbit's position in time.
    reference = nodes[0].copy()
    phase_normal = lorenz(0.0, reference)

    phase_norm = np.linalg.norm(phase_normal)

    if phase_norm < 1e-10:
        raise RuntimeError("Degenerate phase condition.")

    # Residual scaling.
    state_scale = np.array([10.0, 10.0, 10.0])
    phase_scale = 10.0

    def evaluate(v, calculate_jacobian=False):

        X = v[:3 * K].reshape(K, 3)
        T = np.exp(v[-1])
        dt = T / K

        residuals = np.zeros((K, 3))

        jac_rows = []
        jac_cols = []
        jac_values = []

        for k in range(K):

            # Integrate one short segment and its variational matrix.
            w0 = np.concatenate([
                X[k],
                np.eye(3).ravel()
            ])

            segment = solve_ivp(
                augmented_system,
                (0.0, dt),
                w0,
                method="DOP853",
                rtol=2e-9,
                atol=2e-11
            )

            if not segment.success:
                raise RuntimeError("Segment integration failed.")

            endpoint = segment.y[:3, -1]
            M = segment.y[3:, -1].reshape(3, 3)

            next_index = (k + 1) % K

            residuals[k] = (
                endpoint - X[next_index]
            ) / state_scale

            if calculate_jacobian:

                row_start = 3 * k
                col_start = 3 * k
                next_col_start = 3 * next_index

                F_endpoint = lorenz(0.0, endpoint)

                for a in range(3):

                    row = row_start + a

                    for b in range(3):

                        # Derivative with respect to X[k].
                        jac_rows.append(row)
                        jac_cols.append(col_start + b)
                        jac_values.append(
                            M[a, b] / state_scale[a]
                        )

                        # Derivative with respect to X[k+1].
                        jac_rows.append(row)
                        jac_cols.append(next_col_start + b)
                        jac_values.append(
                            (-1.0 if a == b else 0.0)
                            / state_scale[a]
                        )

                    # Derivative with respect to log(T).
                    jac_rows.append(row)
                    jac_cols.append(3 * K)
                    jac_values.append(
                        F_endpoint[a] * dt / state_scale[a]
                    )

        # Phase condition.
        phase_residual = (
            np.dot(X[0] - reference, phase_normal)
            / (phase_norm * phase_scale)
        )

        result = np.concatenate([
            residuals.ravel(),
            [phase_residual]
        ])

        if not calculate_jacobian:
            return result

        # Derivative of the phase condition.
        for b in range(3):
            jac_rows.append(3 * K)
            jac_cols.append(b)
            jac_values.append(
                phase_normal[b] / (phase_norm * phase_scale)
            )

        J = coo_matrix(
            (jac_values, (jac_rows, jac_cols)),
            shape=(3 * K + 1, 3 * K + 1)
        ).tocsr()

        return J

    def residual(v):
        return evaluate(v, calculate_jacobian=False)

    def jacobian(v):
        return evaluate(v, calculate_jacobian=True)

    # Unknowns: all shooting points and log(period).
    v0 = np.concatenate([
        nodes.ravel(),
        [np.log(T_guess)]
    ])

    lower_bounds = np.full(3 * K + 1, -np.inf)
    upper_bounds = np.full(3 * K + 1, np.inf)

    # Keep the period in a reasonable range.
    lower_bounds[-1] = np.log(0.5)
    upper_bounds[-1] = np.log(100.0)

    print("\nRefining with multiple shooting...")

    result = least_squares(
        residual,
        v0,
        jac=jacobian, # type: ignore
        method="trf",
        x_scale="jac",
        bounds=(lower_bounds, upper_bounds),
        max_nfev=120,
        ftol=1e-12,
        xtol=1e-12,
        gtol=1e-12,
        verbose=0
    )

    X = result.x[:3 * K].reshape(K, 3)
    T = np.exp(result.x[-1])

    max_residual = np.max(np.abs(result.fun))

    print("Optimisation:", result.message)
    print(f"Period: {T:.12f}")
    print(f"Maximum scaled residual: {max_residual:.3e}")

    if max_residual > 1e-8:
        raise RuntimeError(
            "Multiple shooting did not converge accurately. "
            "Try a longer initial trajectory."
        )

    return X, T


# ============================================================
# 6. Verify the number and primitive period of section returns
# ============================================================

def verify_orbit(nodes, T, n=N_RETURNS):

    K = len(nodes)
    dt = T / K

    crossings = []
    trajectory = []

    for k in range(K):

        times = np.linspace(0.0, dt, 250)

        segment = solve_ivp(
            lorenz,
            (0.0, dt),
            nodes[k],
            method="DOP853",
            rtol=1e-10,
            atol=1e-12,
            t_eval=times,
            events=section_event
        )

        trajectory.append(segment.y)

        for local_t, state in zip(
            segment.t_events[0],
            segment.y_events[0]
        ):
            global_t = k * dt + local_t
            crossings.append((global_t, state))

    crossings.sort(key=lambda item: item[0])

    # Remove duplicate events if one happens exactly at a
    # shooting-segment boundary.
    unique_crossings = []

    for item in crossings:
        if (
            not unique_crossings
            or abs(item[0] - unique_crossings[-1][0]) > 1e-7
        ):
            unique_crossings.append(item)

    crossing_states = np.array([
        item[1] for item in unique_crossings
    ])

    print(f"\nNumber of upward section crossings: {len(crossing_states)}")

    if len(crossing_states) != n:
        raise RuntimeError(
            f"Expected {n} section crossings, "
            f"but found {len(crossing_states)}."
        )

    # The proper divisors of 15 are 1, 3, and 5.
    proper_divisors = [
        d for d in range(1, n) if n % d == 0
    ]

    print("\nChecking that the orbit does not have a smaller period:")

    primitive = True

    for d in proper_divisors:

        distance = np.linalg.norm(
            crossing_states[0, :2] - crossing_states[d, :2]
        )

        print(f"  Return separation {d}: {distance:.8f}")

        if distance < 1e-3:
            primitive = False

    if primitive:
        print(f"\nVerified numerically: exact return period {n}.")
    else:
        print("\nWarning: the orbit may have a smaller return period.")

    return trajectory, crossing_states


# ============================================================
# 7. Plot the periodic orbit
# ============================================================

def plot_orbit(trajectory, crossing_states):
    orbit = np.concatenate(trajectory, axis=1)

    fig = plt.figure(figsize=(10, 7))
    ax = fig.add_subplot(111, projection="3d")
    k = Knot(orbit.T)
    exterior = k.exterior_manifold()
    #domain = exterior.dirichlet_domain(vertex_epsilon=10.0**-8, displacement = [0.0, 0.0, 0.0], centroid_at_origin=True, maximize_injectivity_radius=True)
    #domain.view()
    C = exterior.cusp_neighborhood()
    C.view(cutoff=0.2)
    k.plot()
    print("The Hyperbolic volume is: ", k.hyperbolic_volume())
    print("The determinant of K is: ", k.determinant())

    ax.plot(
        orbit[0],
        orbit[1],
        orbit[2],
        linewidth=0.8
    )

    ax.scatter(
        crossing_states[:, 0],
        crossing_states[:, 1],
        crossing_states[:, 2],
        color="red",
        s=20,
        label="Section crossings"
    )

    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_zlabel("z")
    ax.set_title("Periodic orbit of the Lorenz system")
    ax.legend()

    plt.tight_layout()
    plt.show()


def get_knot_trajectory():
    long_solution, candidates = find_candidates()

    found_orbit = False

    for i, candidate in enumerate(candidates):

        print(f"\nTrying candidate {i + 1}...")

        try:
            nodes, T = refine_periodic_orbit(
                long_solution,
                candidate
            )

            trajectory, crossing_states = verify_orbit(
                nodes,
                T
            )

            found_orbit = True
            break

        except RuntimeError as error:
            print("Candidate failed:", error)

    if not found_orbit:
        raise RuntimeError(
            "No suitable orbit found. Increase the search duration."
        )

    return trajectory, crossing_states
# ============================================================
# 8. Run everything
# ============================================================

if __name__ == "__main__":

    long_solution, candidates = find_candidates()

    found_orbit = False

    for i, candidate in enumerate(candidates):

        print(f"\nTrying candidate {i + 1}...")

        try:
            nodes, T = refine_periodic_orbit(
                long_solution,
                candidate
            )

            trajectory, crossing_states = verify_orbit(
                nodes,
                T
            )

            found_orbit = True
            break

        except RuntimeError as error:
            print("Candidate failed:", error)

    if not found_orbit:
        raise RuntimeError(
            "No suitable orbit found. Increase the search duration."
        )

    plot_orbit(trajectory, crossing_states)
