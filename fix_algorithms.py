import re

with open('algorithms.py', 'r') as f:
    code = f.read()

# Fix Bipartite Rigid
bipartite_fix = """
                # Alocar
                allocated.append(c_id)
                allocation_map[c_id] = [r_id]
"""
code = code.replace("""
                # Alocar
                allocated.append(c_id)
""", bipartite_fix)

# Now we need to remove the broken reconstruction at the end of bipartite and max flow rigid.
# It looks like:
#     allocation_map = {c_id: [] for c_id in allocated}
#     for c_id in allocated:
#         for r_id, slots in room_schedules.items():
#             if any(s in slots for s in c_dict[c_id]['slots']):
#                 allocation_map[c_id].append(r_id)

broken_reconstruction = """    allocation_map = {c_id: [] for c_id in allocated}
    for c_id in allocated:
        for r_id, slots in room_schedules.items():
            if any(s in slots for s in c_dict[c_id]['slots']):
                allocation_map[c_id].append(r_id)"""

code = code.replace(broken_reconstruction, "")

# We need to initialize allocation_map = {} at the start of these two functions
code = code.replace("    allocated = []\n    waste = 0\n    room_dict = {r['id']: r for r in rooms}", 
                    "    allocated = []\n    waste = 0\n    room_dict = {r['id']: r for r in rooms}\n    allocation_map = {}")

with open('algorithms.py', 'w') as f:
    f.write(code)
print("algorithms.py fixed")
