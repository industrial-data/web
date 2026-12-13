"""Planar, constrained two-link dynamics with a driven tag and a rocking split ring.
Positions are in metres. Only the tag is prescribed. Two bearings carry the ring
above the desk. Small clearance in each eye allows three-axis articulation.
"""

import numpy as np
from math import sin, cos, pi, sqrt, tau
from plan import span

R = 0.0125
ECC = 0.0031
HALF = sqrt(R**2 - ECC**2)
EYE = 0.00512
WIRE = 0.00069
L = 0.0158
B = 0.0196
PITCH = 0.00144


def helix():
    t = np.linspace(-0.9 * tau, 0.98 * tau, 289)
    return np.array([R * np.cos(t), R * np.sin(t) - ECC, PITCH * (t / tau - 0.04)]).T


def vec(a):
    return np.array([cos(a), sin(a)])


def normal(a):
    return np.array([-sin(a), cos(a)])


def tag(t):
    # The finger eases in, pulls toward the near edge and releases.
    u = max(0.0, min(1.0, (t - 0.319) / 0.984))
    v = u * u * u * (10 + u * (-15 + 6 * u))
    return np.array([0.002 + 0.102 * v, -0.079 - 0.013 * v - 0.007 * sin(pi * v)]), -0.12 + 0.11 * v


def pin(t):
    p, theta = tag(t)
    return p - B * vec(theta)


def poses():
    # Unilateral floor constraint on the entire helical wire with an inelastic bounce.
    _, ys, zs = helix().T

    def clearance(rad):
        return EYE + np.min(ys * sin(rad) + zs * cos(rad)) - WIRE

    lo, hi = 0.0, 0.61
    for _ in range(40):
        mid = (lo + hi) / 2
        if clearance(mid) > 0.00001:
            lo = mid
        else:
            hi = mid
    limit = lo
    tilt = -0.062
    spin = 0.0
    # Ring, brass key. Use inertia about the centre of mass and parallel-axis
    # terms via the two centre-of-mass Jacobians. Do not prescribe either yaw.
    q = np.array([-0.53, 0.056])
    dq = np.zeros(2)
    mr, mk = 0.0036, 0.0135
    rr, rk = R, 0.018
    A = 2 * HALF
    C = L + 0.0098
    dt = 1 / (24 * 32)

    def step(t):
        nonlocal tilt, spin, q, dq
        r, k = q
        dr, dk = dq
        J = np.array([-A * normal(r), -C * normal(k)]).T
        H = np.array([-HALF * normal(r) + ECC * vec(r), [0.0, 0.0]]).T
        vel = (pin(t + dt) - pin(t - dt)) / (2 * dt)
        acc = (pin(t + dt) + pin(t - dt) - 2 * pin(t)) / dt**2
        # Regularized kinetic friction on the key and damping at the eyelets.
        vk = vel + J @ dq
        F = -mk * 9.81 * 0.155 * vk / sqrt(vk @ vk + 0.018**2)
        M = np.diag([mr * rr**2, mk * rk**2]) + mk * J.T @ J + mr * H.T @ H
        ac = acc + A * dr**2 * vec(r) + C * dk**2 * vec(k)
        ar = acc + dr**2 * (HALF * vec(r) + ECC * normal(r))
        torque = J.T @ (F - mk * ac) - mr * H.T @ ar
        torque -= np.array([0.000038 * dr, 0.000046 * dk])
        torque -= 0.000016 * (dr - dk) * np.array([1, -1])
        dq += dt * np.linalg.solve(M, torque)
        q += dq * dt
        # Once the wire is resting, the desk reaction balances gravity.
        if tilt < limit or spin < 0:
            spin += dt * ((9.81 * ECC * cos(tilt)) / (R * R / 2 + ECC**2) - 4.5 * spin)
            tilt += dt * spin
            if tilt >= limit:
                tilt = limit
                spin = -0.31 * spin if spin > 1.0 else 0.0

    # Simulate the placement before the camera starts. Only the later pull
    # supplies a driving force during the film.
    for j in range(24 * 32):
        step(-1 + j * dt)
    assert tilt == limit and spin == 0 and np.allclose(dq, 0)
    for i in [0, 91]:
        a, b = span(i)
        for f in range(a, b + 1):
            t = (f - a) / 24 if i == 91 else 0.0
            if i == 91 and f != a:
                for j in range(32):
                    step(t + (j - 32) * dt)
            rt, kt = q
            P, angle = tag(t)
            Q = pin(t) - HALF * vec(rt)
            K = Q - HALF * vec(rt) - L * vec(kt)
            assert clearance(tilt) >= 0
            yield f, (*K, 0), kt, (*Q, EYE), rt, tilt, (*P, 0), angle
