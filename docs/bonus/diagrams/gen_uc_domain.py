"""Generate fig_uc_domain.dot: use case diagram for the two new data-changing areas.

Run: python3 gen_uc_domain.py && neato -n2 -Tpng -Gdpi=150 fig_uc_domain.dot -o fig_uc_domain.png
Positions are in points, origin bottom-left (neato -n2). neato -n2 does not draw
cluster outlines, so each subsystem boundary is an empty rounded box node drawn first.
"""
lines = []
A = lines.append
A('digraph uc_domain {')
A('  graph [fontname="DejaVu Sans", splines=false, bgcolor="white", pad=0.35, outputorder=edgesfirst];')
A('  node  [fontname="DejaVu Sans", fontsize=13, shape=ellipse, style=filled, fillcolor="#ffffff", color="#44546a", penwidth=1.3, fixedsize=true, width=3.45, height=0.52];')
A('  edge  [fontname="DejaVu Sans", fontsize=11.5, color="#44546a", arrowsize=0.7];')

# subsystem boundaries, declared first so they are drawn behind everything
A('  boxM [shape=box, style="rounded,dashed", color="#3f7f3f", fillcolor="none", penwidth=1.6, fixedsize=true, width=11.5, height=5.3, label="", pos="695,790"];')
A('  boxE [shape=box, style="rounded,dashed", color="#3f7f3f", fillcolor="none", penwidth=1.6, fixedsize=true, width=11.5, height=5.4, label="", pos="695,305"];')
A('  labM [shape=plaintext, style="", fillcolor="none", label=<<B>«subsystem» Body measurements (FR-22)</B>>, fontsize=14, pos="695,1012"];')
A('  labE [shape=plaintext, style="", fillcolor="none", label=<<B>«subsystem» Personal records export (FR-24)</B>>, fontsize=14, pos="695,528"];')

# actors
A('  user [shape=none, style="", image="actor.png", label="", fixedsize=true, width=0.5, height=0.85, pos="70,620"];')
A('  ulab [shape=plaintext, style="", label="Registered User", fontsize=13.5, pos="70,552"];')
A('  fs [shape=none, style="", image="actor.png", label="", fixedsize=true, width=0.5, height=0.85, pos="70,210"];')
A('  fslab [shape=plaintext, style="", label="File System", fontsize=13.5, pos="70,142"];')

# body measurements
A('  m1 [label="UC-27  Log Body Measurement", fillcolor="#d5f0d5", color="#3f7f3f", penwidth=2.0, pos="430,800"];')
A('  m2 [label="UC-28  Review Measurement Trend", fillcolor="#d5f0d5", color="#3f7f3f", penwidth=2.0, pos="430,650"];')
A('  m3 [label="Validate measurement values", fillcolor="#f7f7f7", pos="950,800"];')
A('  m5 [label="UC-26  Choose Unit System", fillcolor="#d5f0d5", color="#3f7f3f", penwidth=2.0, pos="950,650"];')
A('  m4 [label="Refuse a future date", fillcolor="#f7f7f7", pos="430,930"];')

# personal records export
A('  e1 [label="UC-29  Export Personal Records", fillcolor="#d5f0d5", color="#3f7f3f", penwidth=2.0, pos="430,300"];')
A('  e2 [label="Collect the user\'s records", fillcolor="#f7f7f7", pos="950,300"];')
A('  e3 [label="Refuse an empty export", fillcolor="#f7f7f7", pos="950,150"];')
A('  e4 [label="Report an unreadable data file", fillcolor="#f7f7f7", pos="430,450"];')

# include / extend relationships
A('  m1 -> m3 [style=dashed, arrowhead=vee, label="«include»"];')
A('  m1 -> m5 [style=dashed, arrowhead=vee, label="«include»"];')
A('  m2 -> m5 [style=dashed, arrowhead=vee, label="«include»"];')
A('  m4 -> m1 [style=dashed, arrowhead=vee, label="«extend»"];')
A('  e1 -> e2 [style=dashed, arrowhead=vee, label="«include»"];')
A('  e3 -> e1 [style=dashed, arrowhead=vee, label="«extend»"];')
A('  e4 -> e1 [style=dashed, arrowhead=vee, label="«extend»"];')

# actor associations
A('  user -> m1 [arrowhead=none]; user -> m2 [arrowhead=none]; user -> e1 [arrowhead=none];')
A('  e1 -> fs [label="writes the CSV file"];')
A('  ulab -> user [style=invis]; fslab -> fs [style=invis];')
A('}')
open("fig_uc_domain.dot", "w").write("\n".join(lines) + "\n")
print("wrote fig_uc_domain.dot")
