
import numpy as np
from scipy.integrate import solve_ivp


# -----------------------------------------
# 1. Hodgkin-Huxley model parameters
# -----------------------------------------

C_m = 1.0

g_Na = 120.0
g_K = 36.0
g_L = 0.3

E_Na = 50.0
E_K = -77.0
E_L = -54.387


# -----------------------------------------
# 2. Voltage-dependent rate equations
# -----------------------------------------

def alpha_m(V):
    x = (V + 40) / 10
    if abs(x) < 1e-7:
        return 1.0
    return x / (-np.expm1(-x))


def beta_m(V):
    return 4 * np.exp(-(V + 65) / 18)


def alpha_h(V):
    return 0.07 * np.exp(-(V + 65) / 20)


def beta_h(V):
    return 1 / (1 + np.exp(-(V + 35) / 10))


def alpha_n(V):
    x = (V + 55) / 10
    if abs(x) < 1e-7:
        return 0.1
    return 0.1 * x / (-np.expm1(-x))


def beta_n(V):
    return 0.125 * np.exp(-(V + 65) / 80)


# -----------------------------------------
# 3. Initial conditions
# -----------------------------------------

V_initial = -65.0

m_initial = alpha_m(V_initial) / (
    alpha_m(V_initial) + beta_m(V_initial)
)

h_initial = alpha_h(V_initial) / (
    alpha_h(V_initial) + beta_h(V_initial)
)

n_initial = alpha_n(V_initial) / (
    alpha_n(V_initial) + beta_n(V_initial)
)

initial_conditions = [
    V_initial,
    m_initial,
    h_initial,
    n_initial
]


# -----------------------------------------
# 4. Gating variable differential equations
# -----------------------------------------

def gating_derivatives(V, m, h, n):

    dm_dt = alpha_m(V) * (1 - m) - beta_m(V) * m
    dh_dt = alpha_h(V) * (1 - h) - beta_h(V) * h
    dn_dt = alpha_n(V) * (1 - n) - beta_n(V) * n

    return dm_dt, dh_dt, dn_dt


# -----------------------------------------
# 5. Calculate ionic currents
# -----------------------------------------

def ionic_currents(V, m, h, n, g_Na_value, g_K_value):

    I_Na = g_Na_value * (m ** 3) * h * (V - E_Na)
    I_K = g_K_value * (n ** 4) * (V - E_K)
    I_L = g_L * (V - E_L)

    return I_Na, I_K, I_L


# -----------------------------------------
# 6. External electrical stimulus
# -----------------------------------------

def external_current(t, I_amp, stim_start, stim_duration):

    if stim_start <= t < stim_start + stim_duration:
        return I_amp

    return 0.0


# -----------------------------------------
# 7. Hodgkin-Huxley model
# -----------------------------------------

def hodgkin_huxley(
    t, y, I_amp, g_Na_value, g_K_value,
    stim_start, stim_duration
):

    V, m, h, n = y

    I_Na, I_K, I_L = ionic_currents(
        V, m, h, n, g_Na_value, g_K_value
    )

    I_ext = external_current(
        t, I_amp, stim_start, stim_duration
    )

    dV_dt = (I_ext - I_Na - I_K - I_L) / C_m

    dm_dt, dh_dt, dn_dt = gating_derivatives(V, m, h, n)

    return [dV_dt, dm_dt, dh_dt, dn_dt]


# -----------------------------------------
# 8. Run the simulation
# -----------------------------------------

def run_simulation(
    I_amp=10.0,
    g_Na_value=120.0,
    g_K_value=36.0,
    stim_start=10.0,
    stim_duration=30.0,
    t_end=60.0
):

    t_eval = np.linspace(0, t_end, 3000)

    solution = solve_ivp(
        lambda t, y: hodgkin_huxley(
            t, y, I_amp, g_Na_value, g_K_value,
            stim_start, stim_duration
        ),
        [0, t_end],
        initial_conditions,
        t_eval=t_eval,
        method="RK45",
        max_step=0.05,
        rtol=1e-7,
        atol=1e-9
    )

    if not solution.success:
        raise RuntimeError(solution.message)

    t = solution.t
    V, m, h, n = solution.y

    I_Na, I_K, I_L = ionic_currents(
        V, m, h, n, g_Na_value, g_K_value
    )

    I_ext = np.array([
        external_current(time, I_amp, stim_start, stim_duration)
        for time in t
    ])

    P_Na = m ** 3 * h
    P_K = n ** 4

    return {
        "time": t,
        "voltage": V,
        "m": m,
        "h": h,
        "n": n,
        "I_Na": I_Na,
        "I_K": I_K,
        "I_L": I_L,
        "I_ext": I_ext,
        "P_Na": P_Na,
        "P_K": P_K
    }


# -----------------------------------------
# 9. Paired-pulse simulation
# -----------------------------------------

def run_paired_pulse_simulation(
    I1=10.0,
    I2=10.0,
    gap=5.0,
    g_Na_value=120.0,
    g_K_value=36.0,
    pulse_duration=2.0,
    t_end=50.0
):

    first_start = 10.0
    second_start = first_start + pulse_duration + gap

    def two_pulse_current(t):

        if first_start <= t < first_start + pulse_duration:
            return I1

        elif second_start <= t < second_start + pulse_duration:
            return I2

        return 0.0

    def two_pulse_model(t, y):

        V, m, h, n = y

        I_Na, I_K, I_L = ionic_currents(
            V, m, h, n,
            g_Na_value,
            g_K_value
        )

        I_ext = two_pulse_current(t)

        dV_dt = (
            I_ext - I_Na - I_K - I_L
        ) / C_m

        dm_dt, dh_dt, dn_dt = gating_derivatives(
            V, m, h, n
        )

        return [dV_dt, dm_dt, dh_dt, dn_dt]

    t_eval = np.linspace(0, t_end, 2000)

    solution = solve_ivp(
        two_pulse_model,
        [0, t_end],
        initial_conditions,
        t_eval=t_eval,
        method="RK45",
        max_step=0.05,
        rtol=1e-7,
        atol=1e-9
    )

    if not solution.success:
        raise RuntimeError(solution.message)

    t = solution.t

    V, m, h, n = solution.y

    I_Na, I_K, I_L = ionic_currents(
        V, m, h, n,
        g_Na_value,
        g_K_value
    )

    I_ext = np.array([
        two_pulse_current(time)
        for time in t
    ])

    return {
        "time": t,
        "voltage": V,
        "m": m,
        "h": h,
        "n": n,
        "I_Na": I_Na,
        "I_K": I_K,
        "I_L": I_L,
        "I_ext": I_ext,
        "P_Na": m ** 3 * h,
        "P_K": n ** 4,
        "second_start": second_start
    }
