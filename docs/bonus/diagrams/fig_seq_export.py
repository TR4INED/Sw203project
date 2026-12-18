"""Draw the FR-24 export sequence diagram.

Run: python3 fig_seq_export.py   ->  fig_seq_export.png
The diagram is generated from the two tables below: edit LIFELINES and MESSAGES, not shapes.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

LIFELINES = [
    ("User", "«actor»"),
    ("Export\nController", "«controller»"),
    ("Export\nService", "«service»"),
    ("Workout\nRepository", ""),
    ("Meal\nRepository", ""),
    ("FoodItem\nRepository", ""),
    ("Goal\nRepository", ""),
    ("Measurement\nRepository", ""),
    ("CsvStore", ""),
    ("Response", "«HTTP»"),
]

# (kind, source, target, label)
MESSAGES = [
    ("call",   0, 1, "GET /export"),
    ("call",   1, 2, "build(user_id, units)"),
    ("call",   2, 3, "for_user(user_id)"),
    ("call",   3, 8, "read_all(WORKOUTS)"),
    ("return", 8, 3, "rows"),
    ("return", 3, 2, "[Workout]"),
    ("call",   2, 4, "for_user(user_id)"),
    ("return", 4, 2, "[Meal]"),
    ("call",   2, 5, "for_meal(meal_id)   [for each meal]"),
    ("return", 5, 2, "[FoodItem]"),
    ("call",   2, 6, "for_user(user_id)"),
    ("return", 6, 2, "[Goal]"),
    ("call",   2, 7, "for_user(user_id)"),
    ("return", 7, 2, "[Measurement]"),
    ("self",   2, 2, "rows -> CSV text\n(header + one row per record)"),
    ("return", 2, 1, "(csv_text, filename)"),
    ("call",   1, 9, "Response(csv_text, mimetype='text/csv',\nContent-Disposition: attachment)"),
    ("return", 9, 0, "200 OK + the file download"),
    ("call",   1, 0, "flash(error) + redirect('/export')\n302, no partial file"),
]
ALT_FROM = 18
ALT_LABEL = "[else: a data file cannot be read (OSError)]"

MARGIN, TOP, DY, SELF_DY = 0.042, 0.885, 0.0405, 0.058
fig, ax = plt.subplots(figsize=(21.0, 11.0), dpi=150)
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

n = len(LIFELINES)
step = (1 - 2 * MARGIN) / (n - 1)
xs = [MARGIN + i * step for i in range(n)]
box_w = step * 0.90

for i, (name, stereo) in enumerate(LIFELINES):
    x = xs[i]
    ax.add_patch(Rectangle((x - box_w / 2, TOP), box_w, 0.062, facecolor="#eef3fb",
                           edgecolor="#3f5c85", linewidth=1.3, zorder=3))
    ax.text(x, TOP + 0.040, name, ha="center", va="center", fontsize=10.5,
            fontweight="bold", zorder=4, linespacing=1.15)
    if stereo:
        ax.text(x, TOP + 0.012, stereo, ha="center", va="center", fontsize=9.5,
                style="italic", color="#3f5c85", zorder=4)
    ax.plot([x, x], [TOP, 0.012], linestyle=(0, (4, 3)), color="#8c8c8c", linewidth=0.9, zorder=1)

# ---- pass 1: lay out the messages and remember where each one sits
positions = []
y = TOP - 0.055
for index, (kind, src, dst, label) in enumerate(MESSAGES):
    if index == ALT_FROM:
        y -= 0.022          # room for the alt frame header
    positions.append(y)
    y -= SELF_DY if kind == "self" else DY
last_y = positions[-1]

# ---- activation bars
def bar(i, y_top, y_bottom, width=0.007):
    ax.add_patch(Rectangle((xs[i] - width / 2, y_bottom), width, y_top - y_bottom,
                           facecolor="#dfe7f3", edgecolor="#3f5c85", linewidth=0.9, zorder=2))

bar(1, positions[0] + 0.018, positions[-1] - 0.020)
bar(2, positions[1] + 0.018, positions[14] - 0.020)
bar(3, positions[2] + 0.014, positions[5] - 0.014)
bar(4, positions[6] + 0.014, positions[7] - 0.014)
bar(5, positions[8] + 0.014, positions[9] - 0.014)
bar(6, positions[10] + 0.014, positions[11] - 0.014)
bar(7, positions[12] + 0.014, positions[13] - 0.014)
bar(8, positions[3] + 0.014, positions[4] - 0.014)
bar(9, positions[16] + 0.014, positions[17] - 0.014)

# ---- alt frame, drawn before the arrows so the arrows stay on top
alt_top = positions[ALT_FROM] + 0.026
alt_bottom = last_y - 0.052
x_left, x_right = xs[0] - 0.016, xs[-1] + 0.016
ax.add_patch(Rectangle((x_left, alt_bottom), x_right - x_left, alt_top - alt_bottom,
                       fill=False, edgecolor="#8a6d3b", linewidth=1.2, zorder=1))
ax.plot([x_left, x_right], [alt_top, alt_top], color="#8a6d3b", linewidth=1.0,
        linestyle=(0, (3, 2)), zorder=1)
ax.text(x_left + 0.006, alt_top - 0.006, ALT_LABEL, ha="left", va="top",
        fontsize=10.2, color="#8a6d3b", zorder=4)

# ---- pass 2: arrows and labels
for index, (kind, src, dst, label) in enumerate(MESSAGES):
    y = positions[index]
    if kind == "self":
        x = xs[src]
        ax.plot([x, x + 0.028, x + 0.028, x], [y, y, y - 0.026, y - 0.026],
                color="#1f3d63", linewidth=1.3, zorder=3)
        ax.annotate("", xy=(x, y - 0.026), xytext=(x + 0.008, y - 0.026),
                    arrowprops=dict(arrowstyle="-|>", color="#1f3d63", linewidth=1.3,
                                    shrinkA=0, shrinkB=0, mutation_scale=14), zorder=3)
        ax.text(x + 0.036, y - 0.004, label, ha="left", va="top", fontsize=10.2,
                zorder=4, linespacing=1.2)
        continue
    style = "-" if kind == "call" else (0, (5, 3))
    ax.annotate("", xy=(xs[dst], y), xytext=(xs[src], y),
                arrowprops=dict(arrowstyle="-|>", linestyle=style, color="#1f3d63",
                                linewidth=1.35, shrinkA=0, shrinkB=0, mutation_scale=14), zorder=3)
    if index == ALT_FROM:
        ax.text(xs[dst] + 0.012, y - 0.010, label, ha="left", va="top",
                fontsize=10.2, zorder=4, linespacing=1.2)
    else:
        ax.text((xs[src] + xs[dst]) / 2, y + 0.006, label, ha="center", va="bottom",
                fontsize=10.2, zorder=4, linespacing=1.2)

# ---- note
note_x, note_y = xs[8] - 0.10, alt_bottom - 0.048
ax.add_patch(Rectangle((note_x - 0.075, note_y - 0.030), 0.15, 0.030,
                       facecolor="#fffbe6", edgecolor="#b8a24a", linewidth=1.0, zorder=3))
ax.text(note_x, note_y - 0.015, "the other four repositories read\nthrough the same CsvStore",
        ha="center", va="center", fontsize=9.6, zorder=4, linespacing=1.2)

ax.text(0.5, 0.985, "UC-29 Export Personal Records — sequence diagram (FR-24)",
        ha="center", va="top", fontsize=13, fontweight="bold")

fig.savefig("fig_seq_export.png", dpi=150, bbox_inches="tight", facecolor="white")
print("wrote fig_seq_export.png")
