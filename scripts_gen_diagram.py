import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

fig, ax = plt.subplots(figsize=(11, 4.2))
ax.set_xlim(0, 11)
ax.set_ylim(0, 4.2)
ax.axis("off")

boxes = [
    ("Utilisateur", "Utilisateur", 0.3, 1.5, "#2c3e50", "white"),
    ("Interface", "Interface\nGradio", 1.9, 1.5, "#16a085", "white"),
    ("Orchestrateur", "Orchestrateur\nPython\n(conversation.py)", 3.6, 1.5, "#1f5c52", "white"),
    ("LLM", "LLM\n(OpenAI / HF)", 5.5, 2.7, "#2980b9", "white"),
    ("Tools", "Tools +\nFichiers metier\n(xlsx / csv / txt)", 5.5, 0.3, "#b9770e", "white"),
    ("Reponse", "Reponse\nfinale", 7.6, 1.5, "#1f5c52", "white"),
    ("Satisfaction", "Satisfaction\n(boutons)", 9.1, 2.7, "#8e44ad", "white"),
    ("Logs", "Logs CSV\n(journal +\nsatisfaction)", 9.1, 0.3, "#7f8c8d", "white"),
]

w, h = 1.5, 1.05
centers = {}
for key, text, x, y, color, tcolor in boxes:
    rect = mpatches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.08",
                                    linewidth=0, facecolor=color)
    ax.add_patch(rect)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color=tcolor, fontsize=9, fontweight="bold")
    centers[key] = (x, y, w, h)

def arrow(a, b, curve=0.0):
    xa, ya, wa, ha = centers[a]
    xb, yb, wb, hb = centers[b]
    pa = (xa + wa, ya + ha / 2)
    pb = (xb, yb + hb / 2)
    ax.annotate("", xy=pb, xytext=pa,
                arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.6,
                                connectionstyle=f"arc3,rad={curve}"))

arrow("Utilisateur", "Interface")
arrow("Interface", "Orchestrateur")
arrow("Orchestrateur", "LLM", curve=0.25)
arrow("LLM", "Orchestrateur", curve=0.25)
arrow("Orchestrateur", "Tools", curve=-0.25)
arrow("Tools", "Orchestrateur", curve=-0.25)
arrow("Orchestrateur", "Reponse")
arrow("Reponse", "Satisfaction", curve=0.25)
arrow("Reponse", "Logs", curve=-0.25)

plt.title("Architecture de l'assistant - Cliford / Hotel Lakou Soleil", fontsize=11, pad=12)
plt.tight_layout()
plt.savefig("/home/claude/hotel-assistant/architecture.png", dpi=160)
print("diagramme genere")
