"""Sight-glass dynamics. SI units, local x across, y up, z toward the camera."""

import numpy as np
from stage import *


def simulation(count=340):
    # A thin observation volume in an aerated tray. The glass cuts off the
    # inlet and outlet, not the flow. Inlet lanes represent perforations below.
    gen = np.random.default_rng(701)
    rand = gen.uniform
    n = count
    width = 0.196
    grav = 9.81
    rho = 860.0
    tension = 0.030
    # Reflecting cosine modes. No zero mode, hence no accumulating liquid volume.
    wavenumber = np.arange(1, 37) * pi / width
    omega2 = (grav * wavenumber + tension / rho * wavenumber**3) * np.tanh(0.105 * wavenumber)
    damping = 2.65 + 0.000038 * wavenumber**2
    displacement = rand(-0.001, 0.001, len(omega2)) * np.exp(-0.012 * wavenumber)
    velocity = displacement * 0
    xplot = np.linspace(-width / 2, width / 2, 125)
    basis = np.cos(np.outer(xplot + width / 2, wavenumber))
    r = 0.00078 + 0.00463 * rand(0, 1, n) ** 2
    x = rand(-0.08, 0.08, n)
    y = rand(-0.101, 0.023, n)
    z = rand(-0.029, 0.003, n)
    v = rand(0, 0.15, n)
    u = rand(-0.02, 0.04, n)
    phase = rand(0, tau, n)
    # Large bubbles flatten and wobble. Small ones are surface-tension dominated.
    eotvos = 4 * grav * rho * r**2 / tension
    drag = 0.52 + 0.32 * eotvos / (3 + eotvos)
    cap = np.full(n, -1.0)
    burst = rand(0.048, 0.146, n)
    dt = 1 / (24 * 12)
    start = frames(35)[0]
    for f in range(start - 34, frames(38)[1] + 1):
        for step in range(12):
            t = (f - start) / 24 + dt * step
            # Wave field receives local impulses when a film breaks. Weak low
            # frequency forcing represents fluctuations in tray crossflow.
            velocity += dt * (-omega2 * displacement - damping * velocity)
            velocity[0] += dt * 0.184 * cos(9.8 * t)
            velocity[2] += dt * 0.284 * sin(18.8 * t)
            displacement += dt * velocity
            profile = (
                0.018
                + basis @ displacement
                + 0.004 * np.exp((np.abs(xplot) - 0.08) / 0.005).clip(0, 1)
            )
            level = np.interp(x, xplot, profile)
            run = cap < 0
            v[run] += dt * (0.68 * grav - 0.375 * drag[run] * v[run] * abs(v[run]) / r[run])
            y[run] += dt * v[run]
            # Crossflow with lateral wakes, reduced slip near either edge.
            drift = (
                0.024 + 0.031 * np.sin(67 * y + 14 * t) + 0.024 * np.cos(18 * t + phase + 93 * y)
            )
            u += dt * 24 * (drift - u)
            x += dt * u * np.clip((0.086 - abs(x)) / 0.011, 0, 1)
            hit = run & (y + 0.71 * r >= level)
            cap[hit] = 0
            above = cap >= 0
            cap[above] += dt
            y[above] = level[above] - 0.44 * r[above]
            end = cap >= burst
            if end.any():
                k = wavenumber
                impulse = np.cos(np.outer(x[end] + width / 2, k)) * np.exp(
                    -0.5 * np.outer(r[end], k) ** 2
                )
                velocity -= 0.00255 * ((r[end] / 0.003) ** 2 @ impulse)
                # Re-enter the pool below the aperture after bursting.
                lane = gen.integers(-5, 5, end.sum())
                x[end] = lane * 0.016 + rand(-0.004, 0.004, end.sum())
                y[end] = -0.101
                z[end] = rand(-0.031, 0.003, end.sum())
                cap[end] = -1.0
                v[end] = 0
        if f < start:
            continue
        if f > frames(36)[1] and f < frames(38)[0] - 1:
            continue
        if f >= frames(38)[0] and (f - frames(38)[0]) % 3 and f != frames(38)[1]:
            continue
        squash = 1 - 0.31 * eotvos / (3.5 + eotvos) + 0.052 * np.sin(29 * t + phase)
        scale = np.clip(1.7 * (1 - cap / burst), 0, 1) ** 0.42
        squash[cap >= 0] *= 0.78
        # Depth, angular motion and horizontal breadth all vary independently.
        assert np.isfinite(profile).all() and np.max(np.abs(profile - 0.018)) < 0.021
        yield (
            f,
            xplot,
            profile,
            np.column_stack([x, y, z, r, scale / np.sqrt(squash), scale * squash, phase]),
        )


def animate(parent):
    amber = material("Amber • rear path", "ae5003", 0.39, 0.31, emit=0.31, grain=(96, 0.45, 0.0022))
    sky = material("Wet steel • inside", "302322", 0.24, 0.58, grain=(144, 0.29, 0.0014))
    lathe(
        "Opaque port • block spill behind collar",
        [(-0.086, 0.145, 0.145, 0, 0), (-0.086, 0.085, 0.085, 0, 0), (-0.042, 0.085, 0.085, 0, 0)],
        iron,
        parent,
        144,
    )
    lathe(
        "Interior • steel throat",
        [(-0.076, 0.086, 0.086, 0, 0), (0.016, 0.086, 0.086, 0, 0)],
        iron,
        parent,
        144,
    )
    lathe(
        "Interior • shadow", [(-0.067, 0.089, 0.089, 0, 0), (-0.067, 0, 0, 0, 0)], sky, parent, 120
    )
    # The wet edge is a rolled surface that joins the far face and a tinted
    # front sheet. The bright moving lip catches light behind the glass.
    goldfilm = material("Vapour • glancing reflection", "f58c1b", 0.093, 0.64, emit=0.14)
    nt = goldfilm.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Coat Weight"].default_value = 0.65
    facing = nt.nodes.new("ShaderNodeLayerWeight")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    for pos, col in ((0, "be5311"), (0.39, "b95609"), (0.79, "e28619"), (1, "ffc25e")):
        point = (
            ramp.color_ramp.elements[round(pos)]
            if pos in (0, 1)
            else ramp.color_ramp.elements.new(pos)
        )
        point.color = (*color(col), 1)
    nt.links.new(facing.outputs["Facing"], ramp.inputs["Fac"])
    for k in ("Base Color", "Emission Color"):
        nt.links.new(ramp.outputs[0], bs.inputs[k])
    liquid = material("Amber • front path", "eb7013", 0.16, 0.22, emit=0.19)
    liquid.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.091
    meniscus = material("Rolling surface", "e7952a", 0.112, 0.41, emit=0.28)
    material_list = [amber, meniscus, liquid]
    foam = material("Froth • highlights", "ffcd6c", 0.145, 0.43, emit=0.53)
    # Rim condensate sits above the free surface on the inside of the pane.
    for i in range(67):
        x = U(-0.076, 0.076)
        y = U(0.032, 0.086)
        if hypot(x, y) < 0.084:
            r = U(0.00021, 0.00134)
            oval("Condensation", (x, y, 0.0154), (r, r * U(1, 2.4), r * 0.62), chrome, parent, 12)
    for pos, power, tint, size in [
        ((-0.044, 0.063, 0.008), 0.143, "ffde99", 0.041),
        ((0.046, -0.034, 0.009), 0.053, "ffbf56", 0.031),
    ]:
        lamp(pos, (0, -0.035, -0.028), power, tint, size, parent)
    bubbles = []
    layers = []
    last = None
    for f, xx, profile, field in simulation():
        t = f / 24
        if not bubbles:
            for j, (_, _, _, r, *_) in enumerate(field):
                bubbles.append(
                    oval(
                        "Vapour • tray",
                        zero,
                        (r,) * 3,
                        foam if r < 0.00118 else goldfilm,
                        parent,
                        16,
                    )
                )
        for b, (x, y, z, r, a, h, phase) in zip(bubbles, field):
            key(b, "location", f, (x, y, z))
            key(b, "scale", f, (a, h, a))
        # A wetting lip at the front of the liquid and a corrugated free surface
        # across the viewing depth. The last row meets the translucent sheet.
        bottom = np.full_like(profile, -0.089)

        def row(depth, yy):
            return list(zip(xx, yy, np.full_like(xx, depth)))

        line = [row(-0.039, bottom)]
        for j in range(10):
            u = j / 9
            wave = 0.0014 * np.sin(191 * xx + 6 * u + 12 * t) * sin(pi * u)
            line.append(row(-0.039 + u * 0.049, profile + wave + 0.0022 * (u**11)))
        line += [row(0.011, profile + 0.0016), row(0.0114, profile - 0.00036), row(0.0114, bottom)]
        sections = (line[:2], line[1:-1], line[-2:])
        if not layers:
            for idx, rows in enumerate(sections):
                water = grid(
                    ("Liquid • depth", "Meniscus • capillary waves", "Liquid • near face")[idx],
                    rows,
                    material_list[idx],
                    parent,
                    False,
                )
                water.shape_key_add(name="Rest")
                layers.append([water, None])
        for pair, rows in zip(layers, sections):
            water, previous = pair
            wave = water.shape_key_add(name=f"Surface {f}")
            wave.data.foreach_set("co", np.asarray(rows, dtype=np.float32).ravel())
            if previous:
                key(previous, "value", f, 0)
                key(wave, "value", last, 0)
            else:
                key(wave, "value", f - 1, 0)
            key(wave, "value", f, 1)
            pair[1] = wave
        last = f
