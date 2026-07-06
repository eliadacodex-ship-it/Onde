# =========================================================
#               CALCULATEUR DE ONDE RADIO
#        Analyse des pertes radio - Cas de Goma
# =========================================================

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import math
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

try:
    from PIL import Image, ImageTk, ImageEnhance
except ImportError:
    Image = None
    ImageTk = None


BASE_DIR = Path(__file__).resolve().parent
BACKGROUND_IMAGE = BASE_DIR / "img1.jpg"

BG_DARK = "#061018"
PANEL_BG = "#13232D"
PANEL_BG_SOFT = "#172A35"
CARD_BG = "#091923"
ACCENT = "#34D5FF"
MUTED = "#B7CBD5"
dernier_resultat = {}

# =========================================================
# FONCTION DE CALCUL
# =========================================================

def calculer_perte():
    global dernier_resultat

    try:
        frequence = float(entry_frequence.get())
        distance = float(entry_distance.get())

        if frequence <= 0 or distance <= 0:
            messagebox.showwarning(
                "Attention",
                "La fréquence et la distance doivent être positives."
            )
            return

        # =================================================
        # FORMULE FSPL
        # =================================================

        perte = 32.44 + 20 * math.log10(distance) + 20 * math.log10(frequence)

        resultat_var.set(f"{perte:.2f} dB")

        # =================================================
        # ANALYSE DE LA QUALITE
        # =================================================

        if perte < 90:
            niveau = "SIGNAL EXCELLENT"
            couleur = "#00E676"

            solution = """
✔ Très bonne couverture radio
✔ Communication stable
✔ Aucun problème majeur détecté
✔ Réseau adapté à la zone rurale
"""

        elif perte < 120:
            niveau = "SIGNAL MOYEN"
            couleur = "#FFD600"

            solution = """
✔ Ajouter une antenne directionnelle
✔ Réduire les obstacles
✔ Augmenter légèrement la hauteur du pylône
✔ Optimiser la fréquence radio
"""

        else:
            niveau = "FORTE PERTE RADIO"
            couleur = "#FF1744"

            solution = """
✔ Installer un répéteur radio
✔ Utiliser une antenne à gain élevé
✔ Ajouter une tour plus haute
✔ Augmenter la puissance d’émission
✔ Installer plusieurs relais radio
✔ Utiliser la fibre optique comme liaison
"""

        label_niveau.config(
            text=niveau,
            fg=couleur
        )

        # =================================================
        # AFFICHAGE DES SOLUTIONS
        # =================================================

        zone_solution.delete("1.0", tk.END)
        zone_solution.insert(tk.END, solution)

        dernier_resultat = {
            "frequence": frequence,
            "distance": distance,
            "perte": perte,
            "niveau": niveau,
            "solution": solution.strip()
        }

        # =================================================
        # AFFICHER LE GRAPHIQUE
        # =================================================

        afficher_graphique(frequence)

    except:
        messagebox.showerror(
            "Erreur",
            "Veuillez entrer des valeurs numériques valides."
        )


# =========================================================
# EXPORT PDF
# =========================================================

def exporter_pdf():

    if not dernier_resultat:
        messagebox.showwarning(
            "Export PDF",
            "Veuillez d'abord calculer un résultat avant d'exporter."
        )
        return

    fichier_pdf = filedialog.asksaveasfilename(
        title="Exporter le résultat en PDF",
        defaultextension=".pdf",
        filetypes=[("Fichier PDF", "*.pdf")]
    )

    if not fichier_pdf:
        return

    frequence = dernier_resultat["frequence"]
    distance = dernier_resultat["distance"]
    perte = dernier_resultat["perte"]
    niveau = dernier_resultat["niveau"]
    solution = dernier_resultat["solution"]

    distances = list(range(1, 51))
    pertes = [
        32.44 + 20 * math.log10(d) + 20 * math.log10(frequence)
        for d in distances
    ]

    with PdfPages(fichier_pdf) as pdf:
        page = plt.figure(figsize=(8.27, 11.69))
        page.patch.set_facecolor("white")

        page.text(
            0.5,
            0.94,
            "Calculateur de Onde Radio",
            ha="center",
            fontsize=20,
            fontweight="bold",
            color="#0A6D86"
        )

        resume = (
            f"Frequence : {frequence} MHz\n"
            f"Distance : {distance} km\n"
            f"Perte calculee : {perte:.2f} dB\n"
            f"Niveau : {niveau}"
        )

        page.text(
            0.10,
            0.83,
            resume,
            fontsize=13,
            color="#061018",
            linespacing=1.7
        )

        page.text(
            0.10,
            0.68,
            "Solutions proposees",
            fontsize=15,
            fontweight="bold",
            color="#0A6D86"
        )

        page.text(
            0.10,
            0.50,
            solution,
            fontsize=12,
            color="#061018",
            linespacing=1.5
        )

        ax_pdf = page.add_axes([0.12, 0.10, 0.78, 0.30])
        ax_pdf.plot(distances, pertes, color="#0A6D86", linewidth=2.5, marker="o")
        ax_pdf.set_title("Evolution des pertes des ondes radio")
        ax_pdf.set_xlabel("Distance (km)")
        ax_pdf.set_ylabel("Perte (dB)")
        ax_pdf.grid(True, alpha=0.35)

        pdf.savefig(page)
        plt.close(page)

    messagebox.showinfo(
        "Export PDF",
        "Le résultat a été exporté en PDF avec succès."
    )


# =========================================================
# REINITIALISATION
# =========================================================

def reinitialiser_infos():
    global dernier_resultat

    entry_frequence.delete(0, tk.END)
    entry_distance.delete(0, tk.END)
    resultat_var.set("")
    label_niveau.config(text="")
    zone_solution.delete("1.0", tk.END)
    dernier_resultat = {}

    figure.clear()
    canvas.draw()


# =========================================================
# FONCTION GRAPHIQUE
# =========================================================

def afficher_graphique(frequence):

    distances = []
    pertes = []

    for d in range(1, 51):

        perte = 32.44 + 20 * math.log10(d) + 20 * math.log10(frequence)

        distances.append(d)
        pertes.append(perte)

    figure.clear()

    ax = figure.add_subplot(111)

    ax.plot(
        distances,
        pertes,
        color=ACCENT,
        linewidth=3,
        marker="o"
    )

    ax.set_title(
        "Evolution des pertes des ondes radio",
        fontsize=15,
        fontweight="bold",
        color="white"
    )

    ax.set_xlabel(
        "Distance (km)",
        fontsize=12,
        color="white"
    )

    ax.set_ylabel(
        "Perte (dB)",
        fontsize=12,
        color="white"
    )

    ax.grid(True, color="#4F6772", alpha=0.55)

    ax.set_facecolor(PANEL_BG)

    figure.patch.set_facecolor(PANEL_BG_SOFT)

    ax.tick_params(colors='white')

    canvas.draw()


# =========================================================
# FENETRE PRINCIPALE
# =========================================================

root = tk.Tk()

root.title("Calculateur de Onde Radio")

root.geometry("1300x750")

root.configure(bg=BG_DARK)

# =========================================================
# IMAGE DE FOND
# =========================================================

background_photo = None


def ajouter_background():
    global background_photo

    if Image is None or ImageTk is None or not BACKGROUND_IMAGE.exists():
        return

    image_originale = Image.open(BACKGROUND_IMAGE)
    label_background = tk.Label(root, bd=0)
    label_background.place(x=0, y=0, relwidth=1, relheight=1)
    label_background.lower()

    def redimensionner_background(event=None):
        global background_photo

        largeur = max(root.winfo_width(), 1)
        hauteur = max(root.winfo_height(), 1)
        ratio_fenetre = largeur / hauteur
        ratio_image = image_originale.width / image_originale.height

        if ratio_image > ratio_fenetre:
            nouvelle_hauteur = hauteur
            nouvelle_largeur = int(hauteur * ratio_image)
        else:
            nouvelle_largeur = largeur
            nouvelle_hauteur = int(largeur / ratio_image)

        image_redimensionnee = image_originale.resize(
            (nouvelle_largeur, nouvelle_hauteur),
            Image.Resampling.LANCZOS
        )

        gauche = (nouvelle_largeur - largeur) // 2
        haut = (nouvelle_hauteur - hauteur) // 2
        image_redimensionnee = image_redimensionnee.crop(
            (gauche, haut, gauche + largeur, haut + hauteur)
        )

        image_redimensionnee = ImageEnhance.Brightness(image_redimensionnee).enhance(0.62)
        voile = Image.new("RGBA", (largeur, hauteur), (2, 8, 12, 78))
        image_redimensionnee = image_redimensionnee.convert("RGBA")
        image_redimensionnee.alpha_composite(voile)

        background_photo = ImageTk.PhotoImage(image_redimensionnee)
        label_background.config(image=background_photo)
        label_background.lower()

    root.bind("<Configure>", redimensionner_background)
    root.after(100, redimensionner_background)


ajouter_background()

# =========================================================
# STYLE
# =========================================================

style = ttk.Style()

style.theme_use("clam")

style.configure(
    "TLabel",
    background=PANEL_BG_SOFT,
    foreground="white",
    font=("Segoe UI", 12)
)

style.configure(
    "TButton",
    font=("Segoe UI", 12, "bold"),
    padding=10,
    background="#0A6D86",
    foreground="white"
)

style.map(
    "TButton",
    background=[
        ("active", "#0FA8C8"),
        ("pressed", "#075A70")
    ],
    foreground=[
        ("active", "white"),
        ("pressed", "white")
    ]
)

style.configure(
    "TEntry",
    font=("Segoe UI", 12),
    fieldbackground="#EAF8FC",
    foreground=BG_DARK
)

# =========================================================
# TITRE
# =========================================================

titre = tk.Label(
    root,
    text="CALCULATEUR DE ONDE RADIO",
    bg=BG_DARK,
    fg=ACCENT,
    font=("Segoe UI", 26, "bold")
)

titre.pack(pady=20)

# =========================================================
# FRAME PRINCIPAL
# =========================================================

frame_principal = tk.Frame(
    root,
    bg=PANEL_BG,
    highlightthickness=1,
    highlightbackground="#8DEEFF",
    highlightcolor="#8DEEFF",
    bd=0
)

frame_principal.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=10
)

# =========================================================
# PARTIE GAUCHE
# =========================================================

frame_gauche = tk.Frame(
    frame_principal,
    bg=PANEL_BG_SOFT,
    highlightthickness=1,
    highlightbackground="#456B78",
    bd=0
)

frame_gauche.pack(
    side="left",
    fill="y",
    padx=20,
    pady=20
)

# =========================================================
# FREQUENCE
# =========================================================

label_frequence = ttk.Label(
    frame_gauche,
    text="Fréquence (MHz)"
)

label_frequence.pack(anchor="w", pady=5)

entry_frequence = ttk.Entry(
    frame_gauche,
    width=35
)

entry_frequence.pack(pady=5)

# =========================================================
# DISTANCE
# =========================================================

label_distance = ttk.Label(
    frame_gauche,
    text="Distance (km)"
)

label_distance.pack(anchor="w", pady=5)

entry_distance = ttk.Entry(
    frame_gauche,
    width=35
)

entry_distance.pack(pady=5)

# =========================================================
# BOUTON
# =========================================================

btn_calcul = ttk.Button(
    frame_gauche,
    text="Calculer",
    command=calculer_perte
)

btn_calcul.pack(pady=20)

btn_export_pdf = ttk.Button(
    frame_gauche,
    text="Exporter en PDF",
    command=exporter_pdf
)

btn_export_pdf.pack(fill="x", pady=(0, 8))

btn_reinitialiser = ttk.Button(
    frame_gauche,
    text="Réinitialiser",
    command=reinitialiser_infos
)

btn_reinitialiser.pack(fill="x", pady=(0, 16))

# =========================================================
# RESULTAT
# =========================================================

label_resultat_titre = tk.Label(
    frame_gauche,
    text="Résultat de la perte",
    bg=PANEL_BG_SOFT,
    fg="white",
    font=("Segoe UI", 13, "bold")
)

label_resultat_titre.pack(pady=10)

resultat_var = tk.StringVar()

label_resultat = tk.Label(
    frame_gauche,
    textvariable=resultat_var,
    bg=CARD_BG,
    fg="#00E676",
    width=25,
    pady=10,
    font=("Segoe UI", 18, "bold"),
    highlightthickness=1,
    highlightbackground="#6EEAFF"
)

label_resultat.pack()

# =========================================================
# NIVEAU
# =========================================================

label_niveau = tk.Label(
    frame_gauche,
    text="",
    bg=PANEL_BG_SOFT,
    font=("Segoe UI", 16, "bold")
)

label_niveau.pack(pady=15)

# =========================================================
# SOLUTIONS
# =========================================================

label_solution = tk.Label(
    frame_gauche,
    text="Solutions proposées",
    bg=PANEL_BG_SOFT,
    fg="white",
    font=("Segoe UI", 14, "bold")
)

label_solution.pack(pady=10)

zone_solution = tk.Text(
    frame_gauche,
    width=42,
    height=12,
    bg=CARD_BG,
    fg="white",
    insertbackground="white",
    relief="flat",
    font=("Consolas", 11),
    highlightthickness=1,
    highlightbackground="#456B78"
)

zone_solution.pack()

# =========================================================
# PARTIE DROITE
# =========================================================

frame_droite = tk.Frame(
    frame_principal,
    bg=PANEL_BG_SOFT,
    highlightthickness=1,
    highlightbackground="#456B78",
    bd=0
)

frame_droite.pack(
    side="right",
    fill="both",
    expand=True,
    padx=20,
    pady=20
)


figure = plt.Figure(
    figsize=(8, 6),
    dpi=100
)

canvas = FigureCanvasTkAgg(
    figure,
    master=frame_droite
)

canvas.draw()

canvas.get_tk_widget().configure(
    bg=PANEL_BG_SOFT,
    highlightthickness=1,
    highlightbackground="#DDF9FF"
)

canvas.get_tk_widget().pack(
    fill="both",
    expand=True
)

# =========================================================
# FOOTER
# =========================================================

footer = tk.Label(
    root,
    text="Projet Radio - Analyse des pertes d’ondes radio en zone rurale de Goma",
    bg=BG_DARK,
    fg=MUTED,
    font=("Segoe UI", 10)
)

footer.pack(pady=10)

# =========================================================
# LANCEMENT
# =========================================================

root.mainloop()
