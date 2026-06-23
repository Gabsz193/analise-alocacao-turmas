from data_loader import load_data
from algorithms import dsatur_heuristic, bipartite_matching, max_flow_min_cost, ilp_allocation

classes, rooms = load_data()
classes = classes[:20]
rooms = rooms[:5]

print("DSATUR:", dsatur_heuristic(classes, rooms))
print("Bipartite:", bipartite_matching(classes, rooms))
print("MaxFlow:", max_flow_min_cost(classes, rooms))
print("ILP:", ilp_allocation(classes, rooms))
