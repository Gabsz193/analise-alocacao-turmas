import re

with open('algorithms.py', 'r') as f:
    content = f.read()

# DSATUR Fragmented
content = content.replace(
    "'avg_slack_pct': avg_slack_pct,",
    "'avg_slack_pct': avg_slack_pct,\n        'allocation_map': class_assignments,"
, 1)

# Bipartite Fragmented
content = content.replace(
    "'avg_slack_pct': avg_slack_pct,",
    "'avg_slack_pct': avg_slack_pct,\n        'allocation_map': class_slot_assignments,"
, 1)

# Max Flow Fragmented
content = content.replace(
    "'avg_slack_pct': avg_slack_pct,",
    "'avg_slack_pct': avg_slack_pct,\n        'allocation_map': class_slot_assignments,"
, 1)

# ILP Fragmented
content = content.replace(
    "'avg_slack_pct': avg_slack_pct,",
    "'avg_slack_pct': avg_slack_pct,\n        'allocation_map': class_assignments,"
, 1)

# DSATUR Rigid
content = content.replace(
    "avg_slack_pct = (waste / total_cap) if total_cap > 0 else 0",
    "avg_slack_pct = (waste / total_cap) if total_cap > 0 else 0\n    allocation_map = {a['class_id']: [a['room_id']] for a in allocated}"
)
content = content.replace(
    "'avg_slack_pct': avg_slack_pct,",
    "'avg_slack_pct': avg_slack_pct,\n        'allocation_map': allocation_map,"
, 1)

# ILP Rigid
code_ilp = """avg_slack_pct = (waste / total_cap) if total_cap > 0 else 0
    allocation_map = {}
    for (c_id, r_id), var in x.items():
        if var.value() == 1.0:
            allocation_map[c_id] = [r_id]"""
content = content.replace(
    "avg_slack_pct = (waste / total_cap) if total_cap > 0 else 0",
    code_ilp, 1
)
content = content.replace(
    "'avg_slack_pct': avg_slack_pct,",
    "'avg_slack_pct': avg_slack_pct,\n        'allocation_map': allocation_map,"
, 1)

# Bipartite Rigid
content = content.replace(
    "allocated = []",
    "allocated = []\n    allocation_map = {}"
, 1)
content = content.replace(
    "allocated.append(c_id)",
    "allocated.append(c_id)\n                allocation_map[c_id] = [r_id]"
, 1)
content = content.replace(
    "'avg_slack_pct': avg_slack_pct,",
    "'avg_slack_pct': avg_slack_pct,\n        'allocation_map': allocation_map,"
, 1)

# Max Flow Rigid
content = content.replace(
    "allocated = []",
    "allocated = []\n    allocation_map = {}"
, 1)
content = content.replace(
    "allocated.append(c_id)",
    "allocated.append(c_id)\n                        allocation_map[c_id] = [r_id]"
, 1)
content = content.replace(
    "'avg_slack_pct': avg_slack_pct,",
    "'avg_slack_pct': avg_slack_pct,\n        'allocation_map': allocation_map,"
, 1)

with open('algorithms.py', 'w') as f:
    f.write(content)
