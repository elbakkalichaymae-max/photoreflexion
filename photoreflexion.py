#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GSR1 - Mini-projet d'électromagnétisme
Contrôler la réflexion d'une onde électromagnétique par la lumière

Silicium photoconducteur éclairé, onde plane à 40 GHz en incidence normale.

Lancement :  python photoreflexion.py
Dépendances : numpy, matplotlib (tkinter est fourni avec Python)

ATTENTION : les paramètres du matériau ci-dessous sont des valeurs TYPIQUES
du silicium haute résistivité. Remplacez-les par ceux de la fiche technique
du sujet (section "PARAMÈTRES DU MATÉRIAU").
"""

import numpy as np

# =====================================================================
# PARAMÈTRES (modifiables)
# =====================================================================
# --- Constantes physiques
C0 = 299792458.0              # vitesse de la lumière (m/s)
MU0 = 4e-7 * np.pi            # perméabilité du vide (H/m)
EPS0 = 1.0 / (MU0 * C0**2)    # permittivité du vide (F/m)
ETA0 = MU0 * C0               # impédance du vide ~ 376,73 ohm
Q = 1.602176634e-19           # charge élémentaire (C)
H = 6.62607015e-34            # constante de Planck (J.s)

# --- Onde
FREQ = 40e9                   # fréquence (Hz) : imposée par le sujet
OMEGA = 2 * np.pi * FREQ

# --- MATÉRIAU (à remplacer par la fiche technique)
EPS_R = 11.7                  # permittivité relative du silicium
SIGMA_DARK = 0.1              # conductivité dans l'obscurité (S/m) ~ 1 kohm.cm
MU_N = 0.14                   # mobilité des électrons (m^2/V/s)
MU_P = 0.045                  # mobilité des trous (m^2/V/s)
TAU = 100e-6                  # durée de vie des porteurs (s)
ETA_Q = 0.7                   # rendement quantique (fraction de photons -> paires)
ALPHA = 8.5e4                 # coefficient d'absorption optique (1/m), ~850 /cm
LAMBDA_OPT = 808e-9           # longueur d'onde de l'éclairage (m)

E_MAX = 500.0                 # éclairage maximal du curseur (mW/cm^2)
BIT_DURATION = 1.0            # durée d'un bit (ms), affichage uniquement


# =====================================================================
# PHYSIQUE
# =====================================================================
def conductivite(E_mw_cm2):
    """Conductivité (S/m) en fonction de l'éclairage E (mW/cm^2).

    Photoconduction : un photon absorbé crée une paire électron-trou.
        taux de génération G = eta * alpha * I / (h*nu)     [m^-3 s^-1]
        densité de porteurs  dn = G * tau                    [m^-3]
        conductivité         sigma = sigma_obscurité + q (mu_n + mu_p) dn
    """
    E = np.asarray(E_mw_cm2, dtype=float)
    I = E * 10.0                          # mW/cm^2 -> W/m^2  (1 mW/cm^2 = 10 W/m^2)
    h_nu = H * C0 / LAMBDA_OPT            # énergie d'un photon (J)
    dn = ETA_Q * ALPHA * I / h_nu * TAU
    return SIGMA_DARK + Q * (MU_N + MU_P) * dn


def impedance_materiau(sigma):
    """Impédance intrinsèque complexe du matériau (ohm).

    Permittivité complexe : eps_c = eps0*eps_r - j*sigma/omega
    Impédance             : eta_2 = sqrt(mu0 / eps_c)
    """
    eps_c = EPS0 * EPS_R - 1j * np.asarray(sigma) / OMEGA
    return np.sqrt(MU0 / eps_c)


def fresnel_normal(sigma):
    """Coefficients de Fresnel en incidence normale, air -> matériau.

        r = (eta2 - eta0)/(eta2 + eta0)    (réflexion, champ E)
        t = 2 eta2/(eta2 + eta0)           (transmission, champ E)
    Renvoie r, t (complexes), R, T (proportions de puissance).

    R = |r|^2 : puissance réfléchie.
    T = 1 - R : puissance qui ENTRE dans le matériau (elle y est ensuite
    absorbée ; ce n'est pas une puissance ressortant par la face arrière).
    On calcule aussi T par le flux de Poynting pour vérifier le bilan :
        T = Re(1/eta2*) |t|^2 * eta0   (= Re(eta0 / eta2*) |t|^2)
    """
    eta2 = impedance_materiau(sigma)
    r = (eta2 - ETA0) / (eta2 + ETA0)
    t = 2 * eta2 / (eta2 + ETA0)
    R = np.abs(r) ** 2
    T = np.real(ETA0 / np.conj(eta2)) * np.abs(t) ** 2
    return r, t, R, T


def calcul(E):
    """Tout calculer pour un éclairage E (mW/cm^2). Renvoie un dict (R, T en %)."""
    s = conductivite(E)
    r, t, R, T = fresnel_normal(s)
    return dict(E=E, sigma=s, r=r, t=t, R=100 * R, T=100 * T)


def meilleurs_niveaux(n=2001):
    """Deux éclairages donnant des puissances réfléchies les plus différentes.
    R est monotone croissante avec E : on prend donc les deux extrêmes."""
    Es = np.linspace(0, E_MAX, n)
    R = calcul(Es)["R"]
    return Es[np.argmin(R)], Es[np.argmax(R)]


def moduler(message, E0, E1, pts_par_bit=100):
    """Message binaire -> (temps ms, bits, éclairage, puissance réfléchie %)."""
    bits = np.array([int(b) for b in message])
    bits_t = np.repeat(bits, pts_par_bit)
    t = np.arange(len(bits_t)) * BIT_DURATION / pts_par_bit
    E = np.where(bits_t == 1, E1, E0)     # transitoires négligés : créneaux idéaux
    return t, bits_t, E, calcul(E)["R"]


# =====================================================================
# INTERFACE
# =====================================================================
def construire_interface():
    import tkinter as tk
    from tkinter import messagebox
    import matplotlib
    matplotlib.use("TkAgg")
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

    root = tk.Tk()
    root.title("Contrôle de la réflexion d'une onde à 40 GHz par la lumière (Si)")

    # ---------- panneau de gauche : commandes ----------
    left = tk.Frame(root, padx=8, pady=8)
    left.pack(side=tk.LEFT, fill=tk.Y)

    tk.Label(left, text="Éclairage (mW/cm²)", font=("Arial", 10, "bold")).pack(anchor="w")
    var_E = tk.DoubleVar(value=0.0)
    tk.Scale(left, variable=var_E, from_=0, to=E_MAX, resolution=1,
             orient=tk.HORIZONTAL, length=260).pack()

    lbl_E = tk.Label(left, anchor="w", justify="left")
    lbl_sigma = tk.Label(left, anchor="w", justify="left")
    lbl_R = tk.Label(left, anchor="w", justify="left", fg="#b00020",
                     font=("Arial", 11, "bold"))
    lbl_T = tk.Label(left, anchor="w", justify="left", fg="#00508a",
                     font=("Arial", 11, "bold"))
    lbl_sum = tk.Label(left, anchor="w", justify="left")
    for w in (lbl_E, lbl_sigma, lbl_R, lbl_T, lbl_sum):
        w.pack(anchor="w", pady=1)

    tk.Label(left, text="\nNiveaux de la modulation (mW/cm²)",
             font=("Arial", 10, "bold")).pack(anchor="w")
    var_E0 = tk.DoubleVar(value=0.0)
    var_E1 = tk.DoubleVar(value=E_MAX)
    tk.Label(left, text="État 0 :").pack(anchor="w")
    tk.Scale(left, variable=var_E0, from_=0, to=E_MAX, resolution=1,
             orient=tk.HORIZONTAL, length=260).pack()
    tk.Label(left, text="État 1 :").pack(anchor="w")
    tk.Scale(left, variable=var_E1, from_=0, to=E_MAX, resolution=1,
             orient=tk.HORIZONTAL, length=260).pack()

    def optimiser():
        e0, e1 = meilleurs_niveaux()
        var_E0.set(round(e0)); var_E1.set(round(e1))
    tk.Button(left, text="Niveaux de contraste maximal", command=optimiser).pack(pady=3)

    tk.Label(left, text="\nMessage binaire", font=("Arial", 10, "bold")).pack(anchor="w")
    var_msg = tk.StringVar(value="10110010")
    tk.Entry(left, textvariable=var_msg, width=24).pack(anchor="w")
    tk.Button(left, text="Lancer la modulation", command=lambda: lancer()).pack(pady=6)
    lbl_mod = tk.Label(left, anchor="w", justify="left")
    lbl_mod.pack(anchor="w")

    # ---------- panneau de droite : graphiques ----------
    fig = Figure(figsize=(11, 7), constrained_layout=True)
    gs = fig.add_gridspec(3, 2)
    ax_c = fig.add_subplot(gs[:, 0])
    ax_m = fig.add_subplot(gs[0, 1])
    ax_e = fig.add_subplot(gs[1, 1], sharex=ax_m)
    ax_r = fig.add_subplot(gs[2, 1], sharex=ax_m)
    canvas = FigureCanvasTkAgg(fig, master=root)
    canvas.get_tk_widget().pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    Es = np.linspace(0, E_MAX, 500)
    cc = calcul(Es)

    def tracer_courbes():
        e = var_E.get()
        d = calcul(e)
        ax_c.clear()
        ax_c.plot(Es, cc["R"], color="#b00020", label="Puissance réfléchie R")
        ax_c.plot(Es, cc["T"], color="#00508a", label="Puissance entrant dans le matériau T")
        ax_c.plot(Es, cc["R"] + cc["T"], "k--", lw=1, label="R + T")
        ax_c.plot([e], [d["R"]], "o", color="#b00020")
        ax_c.plot([e], [d["T"]], "o", color="#00508a")
        ax_c.axvline(var_E0.get(), color="gray", ls=":")
        ax_c.axvline(var_E1.get(), color="gray", ls=":")
        ax_c.set_title("Bilan de puissance à l'interface air/silicium (40 GHz)")
        ax_c.set_xlabel("Éclairage (mW/cm²)")
        ax_c.set_ylabel("Proportion de la puissance incidente (%)")
        ax_c.set_ylim(-2, 105)
        ax_c.grid(alpha=.3)
        ax_c.legend(loc="center right", fontsize=8)
        canvas.draw_idle()

    def maj(*_):
        d = calcul(var_E.get())
        lbl_E.config(text=f"Éclairage : {d['E']:.0f} mW/cm²")
        lbl_sigma.config(text=f"Conductivité : {d['sigma']:.2f} S/m")
        lbl_R.config(text=f"Puissance réfléchie : {d['R']:.2f} %")
        lbl_T.config(text=f"Puissance entrant dans le matériau : {d['T']:.2f} %")
        lbl_sum.config(text=f"Somme R + T : {d['R'] + d['T']:.2f} %")
        tracer_courbes()

    def lancer():
        msg = var_msg.get().strip()
        if not msg or any(c not in "01" for c in msg):
            messagebox.showerror("Message invalide", "Entrez uniquement des 0 et des 1.")
            return
        E0, E1 = var_E0.get(), var_E1.get()
        t, b, E, R = moduler(msg, E0, E1)
        R0, R1 = calcul(E0)["R"], calcul(E1)["R"]
        lbl_mod.config(text=f"R(0) = {R0:.2f} %   R(1) = {R1:.2f} %\n"
                            f"Contraste = {abs(R1 - R0):.2f} points")
        for a in (ax_m, ax_e, ax_r):
            a.clear(); a.grid(alpha=.3)
        ax_m.step(t, b, where="post", color="k")
        ax_m.set_title(f"Message binaire : {msg}")
        ax_m.set_ylabel("Bit (0/1)"); ax_m.set_yticks([0, 1])
        for i, c in enumerate(msg):
            ax_m.text((i + .5) * BIT_DURATION, .5, c, ha="center", va="center", fontsize=9)
        ax_e.step(t, E, where="post", color="#e6a100")
        ax_e.set_title("Éclairage appliqué"); ax_e.set_ylabel("Éclairage (mW/cm²)")
        ax_r.step(t, R, where="post", color="#b00020")
        ax_r.set_title("Puissance réfléchie au cours du temps")
        ax_r.set_ylabel("Puissance réfléchie (%)"); ax_r.set_xlabel("Temps (ms)")
        canvas.draw_idle()
        tracer_courbes()

    var_E.trace_add("write", maj)
    var_E0.trace_add("write", lambda *_: tracer_courbes())
    var_E1.trace_add("write", lambda *_: tracer_courbes())
    maj()
    lancer()
    root.mainloop()


if __name__ == "__main__":
    construire_interface()
