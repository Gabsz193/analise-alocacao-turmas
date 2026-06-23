import re

with open('algorithms.py', 'r') as f:
    content = f.read()

# For DSATUR Fragmented
content = content.replace(
    "waste += (room_dict[r_id]['capacity'] - classes[cls_idx]['capacity'])",
    "waste += (room_dict[r_id]['capacity'] - classes[cls_idx]['capacity'])\n        slack_sum += (room_dict[r_id]['capacity'] - classes[cls_idx]['capacity']) / classes[cls_idx]['capacity']\n        allocated_slots += 1"
)

# For Bipartite Fragmented
content = content.replace(
    "waste += (room_dict[r_id]['capacity'] - c['capacity'])",
    "waste += (room_dict[r_id]['capacity'] - c['capacity'])\n                slack_sum += (room_dict[r_id]['capacity'] - c['capacity']) / c['capacity']\n                allocated_slots += 1"
)

# For Max Flow Fragmented (Note: Bipartite and MaxFlow Fragmented have the exact same waste line!)
# Wait, if I replace the Bipartite one, it replaces MaxFlow too! Let's check how many times it occurs.
# Actually, the replacement for Bipartite Fragmented above matches Max Flow fragmented and ILP fragmented! Wait, no. ILP fragmented has c_dict[c_id].

# To be safe, let's just use regular expressions or inject initialization `slack_sum = 0; allocated_slots = 0` at the start of assignments.

