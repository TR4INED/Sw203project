"""Generate fig_uc_overall.dot: the overall use case diagram, laid out on an explicit grid.

Run:  python3 gen_uc_overall.py && neato -n2 -Tpng -Gdpi=150 fig_uc_overall.dot -o fig_uc_overall.png
Positions are in points, origin bottom-left (neato -n2). Each column is one actor's
use cases, so every association line is short and nothing crosses.
"""
NEW = {"uc26", "uc27", "uc28", "uc29", "uc30"}
NOT_IMPLEMENTED = {"uc11", "uc16", "uc25", "uc17"}

USE_CASES = {
    "uc01": "UC-01  Register",
    "uc02": "UC-02  Log In",
    "uc03": "UC-03  Log Out",
    "uc04": "UC-04  Manage Profile",
    "uc05": "UC-05  Log Workout",
    "uc06": "UC-06  Manage Workout History",
    "uc08": "UC-08  Log Body Metrics",
    "uc09": "UC-09  Log Meal",
    "uc10": "UC-10  Manage Meal History",
    "uc11": "UC-11  Log Daily Habits",
    "uc15": "UC-15  Manage Goals",
    "uc16": "UC-16  Set Reminder",
    "uc18": "UC-18  View Progress",
    "uc19": "UC-19  Manage Workout Routine",
    "uc20": "UC-20  Publish Routine",
    "uc21": "UC-21  Search Workout Library",
    "uc22": "UC-22  Browse Shared Routines",
    "uc23": "UC-23  Save Shared Routine",
    "uc24": "UC-24  Export Workout File",
    "uc25": "UC-25  Import Workout File",
    "uc26": "UC-26  Choose Unit System",
    "uc27": "UC-27  Log Body Measurement",
    "uc28": "UC-28  Review Measurement Trend",
    "uc29": "UC-29  Export Personal Records",
    "uc30": "UC-30  Use Health Calculators",
    "uc07": "UC-07  Estimate Calories Burned",
    "uc12": "UC-12  Convert Units",
    "uc13": "UC-13  Calculate Health Metrics",
    "uc14": "UC-14  Calculate Workout Metrics",
    "uc17": "UC-17  Send Reminder",
}

COLUMNS = [
    # (actor label, actor y, [(uc id, ...)])
    ("Visitor", 880, ["uc01", "uc02"]),
    ("Registered User", 700, ["uc03", "uc04", "uc05", "uc06", "uc08", "uc09", "uc10", "uc11"]),
    ("Registered User\n(continued)", 880, ["uc15", "uc16", "uc18", "uc19", "uc20", "uc21", "uc22", "uc23"]),
    ("Registered User\n(continued)", 880, ["uc24", "uc25", "uc26", "uc27", "uc28", "uc29", "uc30"]),
    ("System", 420, ["uc07", "uc12", "uc13", "uc14", "uc17"]),
]
# columns 1 and 2 share the left column, 3 and 4 share the middle, 5 is the right column
COLUMN_X = [230, 230, 640, 1050, 1050]
# Left margin: neato -n2 sizes the canvas from node centres, and a plaintext label
# node reports no width, so the first actor's label was being cut off at x=0.
X_OFFSET = 95
UC_DX = 205
ROW_STEP = 64

lines = []
lines.append('digraph uc_overall {')
lines.append('  graph [fontname="DejaVu Sans", splines=false, bgcolor="white", pad=0.3, outputorder=edgesfirst];')
lines.append('  node  [fontname="DejaVu Sans", fontsize=12, shape=ellipse, style=filled, fillcolor="#ffffff", color="#44546a", penwidth=1.3, fixedsize=true, height=0.44];')
lines.append('  edge  [color="#44546a", arrowsize=0.7];')

actor_boxes = []
for index, (label, top_y, ucs) in enumerate(COLUMNS):
    x = COLUMN_X[index] + X_OFFSET
    actor_id = f"actor{index}"
    lines.append(f'  {actor_id} [shape=none, style="", image="actor.png", label="", fixedsize=true, width=0.5, height=0.85, pos="{x},{top_y}"];')
    label_id = f"alabel{index}"
    lines.append(f'  {label_id} [shape=plaintext, style="", label="{label}", fontsize=13, pos="{x},{top_y - 66}"];')
    actor_boxes.append((actor_id, label_id))
    y = top_y
    for uc in ucs:
        label = USE_CASES[uc]
        width = max(2.15, 0.094 * len(label) + 0.58)
        attrs = [f'label="{label}"', f'width={width:.2f}', f'pos="{x + UC_DX},{y}"']
        if uc in NEW:
            attrs += ['fillcolor="#d5f0d5"', 'color="#3f7f3f"', 'penwidth=2.0']
        if uc in NOT_IMPLEMENTED:
            attrs += ['style="filled,dashed"', 'fillcolor="#f2f2f2"', 'fontcolor="#7f7f7f"']
        lines.append(f'  {uc} [{", ".join(attrs)}];')
        lines.append(f'  {actor_id} -> {uc} [arrowhead=none];')
        y -= ROW_STEP

# ---- legend, bottom-left, in the empty space under the first column ----
lines.append('  legendbox [shape=box, style="rounded", color="#bfbfbf", penwidth=1.0, fixedsize=true, width=4.7, height=1.75, label="", pos="305,152"];')
lines.append('  legendtitle [shape=plaintext, style="", fontsize=13, label="Legend", pos="186,190"];')
lines.append('  legendnew [shape=ellipse, style=filled, fillcolor="#d5f0d5", color="#3f7f3f", penwidth=2.0, fixedsize=true, width=0.7, height=0.26, label="", pos="170,150"];')
lines.append('  legendnewtxt [shape=plaintext, style="", fontsize=12, label="new in version 2.0", pos="298,150"];')
lines.append('  legendni [shape=ellipse, style="filled,dashed", fillcolor="#f2f2f2", color="#7f7f7f", penwidth=1.0, fixedsize=true, width=0.7, height=0.26, label="", pos="170,112"];')
lines.append('  legendnitxt [shape=plaintext, style="", fontsize=12, label="not implemented in this release", pos="330,112"];')

lines.append('}')
open("fig_uc_overall.dot", "w").write("\n".join(lines) + "\n")
print("wrote fig_uc_overall.dot", len(lines), "lines")
