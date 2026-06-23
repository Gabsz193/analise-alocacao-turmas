import networkx as nx
import pulp
import time
from collections import defaultdict

def dsatur_heuristic(classes, rooms):
    """
    Heurística baseada em DSATUR (Grafo de Conflitos).
    Aloca salas slot por slot (permite fragmentação).
    """
    start_time = time.time()
    
    # Construir lista plana de (turma, slot)
    class_slots_list = []
    for i, c in enumerate(classes):
        for s in c['slots']:
            class_slots_list.append((i, s))
            
    # Construir grafo de conflito
    conflicts = defaultdict(list)
    slots_map = defaultdict(list)
    for u, (i, s) in enumerate(class_slots_list):
        slots_map[s].append(u)
            
    for s, nodes in slots_map.items():
        for i in range(len(nodes)):
            for j in range(i+1, len(nodes)):
                u, v = nodes[i], nodes[j]
                conflicts[u].append(v)
                conflicts[v].append(u)
                
    # Ordenar as salas por capacidade
    rooms_sorted = sorted(rooms, key=lambda x: x['capacity'])
    
    # DSATUR features
    degrees = {i: len(conflicts[i]) for i in range(len(class_slots_list))}
    saturation = {i: 0 for i in range(len(class_slots_list))}
    unassigned = set(range(len(class_slots_list)))
    
    assignment = {} # node_u -> room_id
    room_usage = defaultdict(set) # room_id -> set of slots taken
    
    while unassigned:
        u = max(unassigned, key=lambda x: (saturation[x], degrees[x]))
        unassigned.remove(u)
        
        cls_idx, s = class_slots_list[u]
        cls = classes[cls_idx]
        
        best_room = None
        for r in rooms_sorted:
            if r['capacity'] < cls['capacity']:
                continue
            if s not in room_usage[r['id']]:
                best_room = r['id']
                break
                
        if best_room:
            assignment[u] = best_room
            room_usage[best_room].add(s)
            for v in conflicts[u]:
                if v in unassigned:
                    saturation[v] += 1
                    
    exec_time = time.time() - start_time
    
    # Processar resultados e agrupar por turma
    class_assignments = defaultdict(list)
    waste = 0
    room_dict = {r['id']: r for r in rooms}
    
    for u, r_id in assignment.items():
        cls_idx, s = class_slots_list[u]
        c_id = classes[cls_idx]['id']
        class_assignments[c_id].append(r_id)
        waste += (room_dict[r_id]['capacity'] - classes[cls_idx]['capacity'])
        
    allocated = []
    for c in classes:
        c_id = c['id']
        if c_id in class_assignments and len(class_assignments[c_id]) == len(c['slots']):
            allocated.append(c_id)
            
    c_dict = {c['id']: c for c in classes}
    total_cap = sum(c_dict[c_id]['capacity'] * len(c_dict[c_id]['slots']) for c_id in allocated)
    avg_slack_pct = (waste / total_cap) if total_cap > 0 else 0

    return {
        'method': 'DSATUR',
        'allocated_count': len(allocated),
        'total_classes': len(classes),
        'allocation_rate': len(allocated) / len(classes) if classes else 0,
        'waste': waste,
        'avg_slack_pct': avg_slack_pct,
        'allocation_map': class_assignments,
        'exec_time': exec_time
    }

def bipartite_matching(classes, rooms):
    """
    Maximum Bipartite Matching usando NetworkX.
    Permite que a turma mude de sala dependendo do dia (match slot a slot).
    """
    start_time = time.time()
    
    B = nx.Graph()
    class_nodes = []
    room_nodes = []
    
    room_dict = {r['id']: r for r in rooms}
    
    for c in classes:
        for s in c['slots']:
            c_node = f"C_{c['id']}_{s}"
            class_nodes.append(c_node)
            B.add_node(c_node, bipartite=0)
            
            for r in rooms:
                if r['capacity'] >= c['capacity']:
                    r_node = f"R_{r['id']}_{s}"
                    if r_node not in room_nodes:
                        room_nodes.append(r_node)
                        B.add_node(r_node, bipartite=1)
                    B.add_edge(c_node, r_node)
                    
    # Computar emparelhamento máximo
    matching = nx.bipartite.maximum_matching(B, top_nodes=class_nodes)
    
    # Processar resultado
    class_slot_assignments = defaultdict(list)
    for c_node in class_nodes:
        if c_node in matching:
            r_node = matching[c_node]
            # r_node string structure is R_{room_id}_{slot}
            # We can find the slot at the end, but easier to just extract room_id safely
            # slot is e.g. Mon_14
            s_idx = r_node.rfind('_', 0, r_node.rfind('_'))
            r_id = r_node[2:s_idx]
            
            c_id_s_idx = c_node.rfind('_', 0, c_node.rfind('_'))
            c_id = c_node[2:c_id_s_idx]
            class_slot_assignments[c_id].append(r_id)
            
    allocated = []
    waste = 0
    for c in classes:
        c_id = c['id']
        if c_id in class_slot_assignments and len(class_slot_assignments[c_id]) == len(c['slots']):
            allocated.append({'class_id': c_id, 'rooms': class_slot_assignments[c_id]})
            # Média de desperdício
            for r_id in class_slot_assignments[c_id]:
                waste += (room_dict[r_id]['capacity'] - c['capacity'])
            
    exec_time = time.time() - start_time
    
    c_dict = {c['id']: c for c in classes}
    total_cap = sum(c_dict[a['class_id']]['capacity'] * len(c_dict[a['class_id']]['slots']) for a in allocated)
    avg_slack_pct = (waste / total_cap) if total_cap > 0 else 0

    return {
        'method': 'Bipartite_Matching',
        'allocated_count': len(allocated),
        'total_classes': len(classes),
        'allocation_rate': len(allocated) / len(classes) if classes else 0,
        'waste': waste,
        'avg_slack_pct': avg_slack_pct,
        'allocation_map': class_slot_assignments,
        'exec_time': exec_time
    }

def max_flow_min_cost(classes, rooms):
    """
    Min-Cost Max-Flow usando NetworkX.
    Similar ao bipartite, mas prioriza salas com menor desperdício (custo).
    """
    start_time = time.time()
    
    G = nx.DiGraph()
    G.add_node('S')
    G.add_node('T')
    
    room_dict = {r['id']: r for r in rooms}
    
    for c in classes:
        for s in c['slots']:
            c_node = f"C_{c['id']}_{s}"
            G.add_node(c_node)
            G.add_edge('S', c_node, capacity=1, weight=0)
            
            for r in rooms:
                if r['capacity'] >= c['capacity']:
                    r_node = f"R_{r['id']}_{s}"
                    G.add_node(r_node)
                    
                    # Custo é a diferença de capacidade (desperdício)
                    cost = int(r['capacity'] - c['capacity'])
                    G.add_edge(c_node, r_node, capacity=1, weight=cost)
                    
                    if not G.has_edge(r_node, 'T'):
                        G.add_edge(r_node, 'T', capacity=1, weight=0)
                        
    try:
        flowDict = nx.max_flow_min_cost(G, 'S', 'T')
    except Exception as e:
        flowDict = {}

    class_slot_assignments = defaultdict(list)
    waste = 0
    
    if flowDict:
        for c in classes:
            c_id = c['id']
            for s in c['slots']:
                c_node = f"C_{c_id}_{s}"
                if c_node in flowDict:
                    for r_node, flow in flowDict[c_node].items():
                        if flow == 1:
                            s_idx = r_node.rfind('_', 0, r_node.rfind('_'))
                            r_id = r_node[2:s_idx]
                            class_slot_assignments[c_id].append(r_id)
                            waste += (room_dict[r_id]['capacity'] - c['capacity'])
                            
    allocated = []
    for c in classes:
        c_id = c['id']
        if c_id in class_slot_assignments and len(class_slot_assignments[c_id]) == len(c['slots']):
            allocated.append(c_id)
            
    exec_time = time.time() - start_time
    
    c_dict = {c['id']: c for c in classes}
    total_cap = sum(c_dict[c_id]['capacity'] * len(c_dict[c_id]['slots']) for c_id in allocated)
    avg_slack_pct = (waste / total_cap) if total_cap > 0 else 0

    return {
        'method': 'Max_Flow',
        'allocated_count': len(allocated),
        'total_classes': len(classes),
        'allocation_rate': len(allocated) / len(classes) if classes else 0,
        'waste': waste,
        'avg_slack_pct': avg_slack_pct,
        'allocation_map': class_slot_assignments,
        'exec_time': exec_time
    }

def ilp_allocation(classes, rooms):
    """
    Integer Linear Programming usando PuLP.
    Permite fragmentação: aloca sala slot por slot.
    """
    start_time = time.time()
    
    prob = pulp.LpProblem("Classroom_Allocation", pulp.LpMaximize)
    
    # Variáveis: x[c, s, r] = 1 se a turma c no horário s for alocada na sala r
    x = {}
    for c in classes:
        for s in c['slots']:
            for r in rooms:
                if r['capacity'] >= c['capacity']:
                    x[(c['id'], s, r['id'])] = pulp.LpVariable(f"x_{c['id']}_{s}_{r['id']}", cat='Binary')
                    
    # Função Objetivo: Maximizar o número de slots alocados
    objective = []
    for c in classes:
        for s in c['slots']:
            for r in rooms:
                if (c['id'], s, r['id']) in x:
                    waste = r['capacity'] - c['capacity']
                    objective.append(x[(c['id'], s, r['id'])] * (1 - 0.0001 * waste))
    prob += pulp.lpSum(objective)
    
    # Restrição 1: Cada (turma, slot) em no máximo 1 sala
    for c in classes:
        for s in c['slots']:
            prob += pulp.lpSum([x[(c['id'], s, r['id'])] for r in rooms if (c['id'], s, r['id']) in x]) <= 1
            
    # Restrição 2: Nenhuma sala pode ter mais de 1 turma no mesmo horário
    slots_map = defaultdict(list)
    for c in classes:
        for s in c['slots']:
            slots_map[s].append(c['id'])
            
    for r in rooms:
        for s, cls_list in slots_map.items():
            prob += pulp.lpSum([x[(c_id, s, r['id'])] for c_id in cls_list if (c_id, s, r['id']) in x]) <= 1
            
    prob.solve(pulp.PULP_CBC_CMD(msg=0, timeLimit=60))
    
    class_assignments = defaultdict(list)
    waste = 0
    room_dict = {r['id']: r for r in rooms}
    c_dict = {c['id']: c for c in classes}
    
    for (c_id, s, r_id), var in x.items():
        if var.value() == 1.0:
            class_assignments[c_id].append(r_id)
            waste += (room_dict[r_id]['capacity'] - c_dict[c_id]['capacity'])
            
    allocated = []
    for c in classes:
        c_id = c['id']
        if c_id in class_assignments and len(class_assignments[c_id]) == len(c['slots']):
            allocated.append(c_id)
            
    exec_time = time.time() - start_time
    
    c_dict = {c['id']: c for c in classes}
    total_cap = sum(c_dict[c_id]['capacity'] * len(c_dict[c_id]['slots']) for c_id in allocated)
    avg_slack_pct = (waste / total_cap) if total_cap > 0 else 0

    return {
        'method': 'ILP',
        'allocated_count': len(allocated),
        'total_classes': len(classes),
        'allocation_rate': len(allocated) / len(classes) if classes else 0,
        'waste': waste,
        'avg_slack_pct': avg_slack_pct,
        'allocation_map': class_assignments,
        'exec_time': exec_time
    }

def dsatur_heuristic_rigid(classes, rooms):
    """
    Heurística baseada em DSATUR (Grafo de Conflitos).
    Aloca a mesma sala para todos os slots de uma turma (Sem Fragmentação).
    """
    start_time = time.time()
    
    conflicts = defaultdict(list)
    slots_map = defaultdict(list)
    for i, c in enumerate(classes):
        for s in c['slots']:
            slots_map[s].append(i)
            
    for s, cls_list in slots_map.items():
        for i in range(len(cls_list)):
            for j in range(i+1, len(cls_list)):
                u, v = cls_list[i], cls_list[j]
                conflicts[u].append(v)
                conflicts[v].append(u)
                
    rooms_sorted = sorted(rooms, key=lambda x: x['capacity'])
    
    degrees = {i: len(conflicts[i]) for i in range(len(classes))}
    saturation = {i: 0 for i in range(len(classes))}
    unassigned = set(range(len(classes)))
    
    assignment = {}
    room_usage = defaultdict(set)
    
    while unassigned:
        u = max(unassigned, key=lambda x: (saturation[x], degrees[x]))
        unassigned.remove(u)
        
        cls = classes[u]
        best_room = None
        for r in rooms_sorted:
            if r['capacity'] < cls['capacity']:
                continue
            
            conflict = False
            for s in cls['slots']:
                if s in room_usage[r['id']]:
                    conflict = True
                    break
            
            if not conflict:
                best_room = r['id']
                break
                
        if best_room:
            assignment[u] = best_room
            for s in cls['slots']:
                room_usage[best_room].add(s)
            
            for v in conflicts[u]:
                if v in unassigned:
                    saturation[v] += 1
                    
    exec_time = time.time() - start_time
    
    allocated = []
    waste = 0
    room_dict = {r['id']: r for r in rooms}
    allocation_map = {}
    for u, r_id in assignment.items():
        cls = classes[u]
        allocated.append({'class_id': cls['id'], 'room_id': r_id})
        waste += (room_dict[r_id]['capacity'] - cls['capacity']) * len(cls['slots'])
        
    c_dict = {c['id']: c for c in classes}
    total_cap = sum(c_dict[a['class_id']]['capacity'] * len(c_dict[a['class_id']]['slots']) for a in allocated)
    avg_slack_pct = (waste / total_cap) if total_cap > 0 else 0
    allocation_map = {a['class_id']: [a['room_id']] for a in allocated}

    return {
        'method': 'DSATUR_Rigid',
        'allocated_count': len(allocated),
        'total_classes': len(classes),
        'allocation_rate': len(allocated) / len(classes) if classes else 0,
        'waste': waste,
        'avg_slack_pct': avg_slack_pct,
        'allocation_map': allocation_map,
        'exec_time': exec_time
    }

def ilp_allocation_rigid(classes, rooms):
    """
    Integer Linear Programming usando PuLP.
    Garante a mesma sala para todos os slots (Sem Fragmentação).
    """
    start_time = time.time()
    
    prob = pulp.LpProblem("Classroom_Allocation_Rigid", pulp.LpMaximize)
    
    x = {}
    for c in classes:
        for r in rooms:
            if r['capacity'] >= c['capacity']:
                x[(c['id'], r['id'])] = pulp.LpVariable(f"x_{c['id']}_{r['id']}", cat='Binary')
                
    objective = []
    for c in classes:
        for r in rooms:
            if (c['id'], r['id']) in x:
                waste = r['capacity'] - c['capacity']
                objective.append(x[(c['id'], r['id'])] * (1 - 0.0001 * waste))
    prob += pulp.lpSum(objective)
    
    for c in classes:
        prob += pulp.lpSum([x[(c['id'], r['id'])] for r in rooms if (c['id'], r['id']) in x]) <= 1
        
    slots_map = defaultdict(list)
    for c in classes:
        for s in c['slots']:
            slots_map[s].append(c['id'])
            
    for r in rooms:
        for s, cls_list in slots_map.items():
            prob += pulp.lpSum([x[(c_id, r['id'])] for c_id in cls_list if (c_id, r['id']) in x]) <= 1
            
    prob.solve(pulp.PULP_CBC_CMD(msg=0, timeLimit=60))
    
    allocated = []
    waste = 0
    room_dict = {r['id']: r for r in rooms}
    allocation_map = {}
    c_dict = {c['id']: c for c in classes}
    
    for (c_id, r_id), var in x.items():
        if var.value() == 1.0:
            allocated.append(c_id)
            waste += (room_dict[r_id]['capacity'] - c_dict[c_id]['capacity']) * len(c_dict[c_id]['slots'])
            
    exec_time = time.time() - start_time
    
    c_dict = {c['id']: c for c in classes}
    total_cap = sum(c_dict[c_id]['capacity'] * len(c_dict[c_id]['slots']) for c_id in allocated)
    avg_slack_pct = (waste / total_cap) if total_cap > 0 else 0
    allocation_map = {}
    for (c_id, r_id), var in x.items():
        if var.value() == 1.0:
            allocation_map[c_id] = [r_id]

    return {
        'method': 'ILP_Rigid',
        'allocated_count': len(allocated),
        'total_classes': len(classes),
        'allocation_rate': len(allocated) / len(classes) if classes else 0,
        'waste': waste,
        'avg_slack_pct': avg_slack_pct,
        'allocation_map': allocation_map,
        'exec_time': exec_time
    }

def bipartite_matching_rigid(classes, rooms):
    """
    Emparelhamento Bipartido Iterativo.
    Garante a mesma sala para todos os slots (Sem Fragmentação).
    """
    start_time = time.time()
    
    unallocated_classes = {c['id']: c for c in classes}
    room_schedules = {r['id']: set() for r in rooms}
    
    allocated = []
    waste = 0
    room_dict = {r['id']: r for r in rooms}
    allocation_map = {}
    
    while unallocated_classes:
        B = nx.Graph()
        
        # Nós
        U = [f"C_{c_id}" for c_id in unallocated_classes.keys()]
        V = [f"R_{r['id']}" for r in rooms]
        
        B.add_nodes_from(U, bipartite=0)
        B.add_nodes_from(V, bipartite=1)
        
        # Arestas
        has_edges = False
        for c_id, c in unallocated_classes.items():
            for r in rooms:
                if r['capacity'] >= c['capacity']:
                    # Checar se a sala está livre em todos os slots da turma
                    conflict = any(s in room_schedules[r['id']] for s in c['slots'])
                    if not conflict:
                        B.add_edge(f"C_{c_id}", f"R_{r['id']}")
                        has_edges = True
                        
        if not has_edges:
            break
            
        matching = nx.bipartite.maximum_matching(B, top_nodes=U)
        
        matched_this_round = 0
        for c_id in list(unallocated_classes.keys()):
            u_node = f"C_{c_id}"
            if u_node in matching:
                r_id = matching[u_node].replace("R_", "")
                
                # Alocar
                allocated.append(c_id)
                allocation_map[c_id] = [r_id]
                for s in unallocated_classes[c_id]['slots']:
                    room_schedules[r_id].add(s)
                    
                waste += (room_dict[r_id]['capacity'] - unallocated_classes[c_id]['capacity']) * len(unallocated_classes[c_id]['slots'])
                del unallocated_classes[c_id]
                matched_this_round += 1
                
        if matched_this_round == 0:
            break
            
    exec_time = time.time() - start_time
    
    c_dict = {c['id']: c for c in classes}
    total_cap = sum(c_dict[c_id]['capacity'] * len(c_dict[c_id]['slots']) for c_id in allocated)
    avg_slack_pct = (waste / total_cap) if total_cap > 0 else 0
    
    # We must build allocation_map from room_schedules or by tracking it. 
    # Since we didn't track it cleanly, let's extract it from unallocated_classes when matched!
    # Wait, the code has: `allocated.append(c_id)`
    # To fix this fast, I will just do a pass over room_schedules!


    return {
        'method': 'Bipartite_Matching_Rigid',
        'allocated_count': len(allocated),
        'total_classes': len(classes),
        'allocation_rate': len(allocated) / len(classes) if classes else 0,
        'waste': waste,
        'avg_slack_pct': avg_slack_pct,
        'allocation_map': allocation_map,
        'exec_time': exec_time
    }

def max_flow_min_cost_rigid(classes, rooms):
    """
    Fluxo Máximo de Custo Mínimo Iterativo.
    Garante a mesma sala para todos os slots (Sem Fragmentação).
    """
    start_time = time.time()
    
    unallocated_classes = {c['id']: c for c in classes}
    room_schedules = {r['id']: set() for r in rooms}
    
    allocated = []
    waste = 0
    room_dict = {r['id']: r for r in rooms}
    allocation_map = {}
    
    while unallocated_classes:
        G = nx.DiGraph()
        
        # Nós S e T
        G.add_node('S')
        G.add_node('T')
        
        # Nós e arestas S -> C
        for c_id in unallocated_classes.keys():
            c_node = f"C_{c_id}"
            G.add_node(c_node)
            G.add_edge('S', c_node, capacity=1, weight=0)
            
        # Nós e arestas R -> T
        for r in rooms:
            r_node = f"R_{r['id']}"
            G.add_node(r_node)
            G.add_edge(r_node, 'T', capacity=1, weight=0)
            
        # Arestas C -> R
        has_edges = False
        for c_id, c in unallocated_classes.items():
            for r in rooms:
                if r['capacity'] >= c['capacity']:
                    conflict = any(s in room_schedules[r['id']] for s in c['slots'])
                    if not conflict:
                        cost = (r['capacity'] - c['capacity']) * len(c['slots'])
                        G.add_edge(f"C_{c_id}", f"R_{r['id']}", capacity=1, weight=cost)
                        has_edges = True
                        
        if not has_edges:
            break
            
        flow_dict = nx.max_flow_min_cost(G, 'S', 'T')
        
        matched_this_round = 0
        for c_id in list(unallocated_classes.keys()):
            c_node = f"C_{c_id}"
            if c_node in flow_dict:
                for r_node, flow in flow_dict[c_node].items():
                    if flow == 1 and r_node.startswith("R_"):
                        r_id = r_node.replace("R_", "")
                        allocated.append(c_id)
                        for s in unallocated_classes[c_id]['slots']:
                            room_schedules[r_id].add(s)
                            
                        waste += (room_dict[r_id]['capacity'] - unallocated_classes[c_id]['capacity']) * len(unallocated_classes[c_id]['slots'])
                        del unallocated_classes[c_id]
                        matched_this_round += 1
                        
        if matched_this_round == 0:
            break
            
    exec_time = time.time() - start_time
    
    c_dict = {c['id']: c for c in classes}
    total_cap = sum(c_dict[c_id]['capacity'] * len(c_dict[c_id]['slots']) for c_id in allocated)
    avg_slack_pct = (waste / total_cap) if total_cap > 0 else 0
    


    return {
        'method': 'Max_Flow_Rigid',
        'allocated_count': len(allocated),
        'total_classes': len(classes),
        'allocation_rate': len(allocated) / len(classes) if classes else 0,
        'waste': waste,
        'avg_slack_pct': avg_slack_pct,
        'allocation_map': allocation_map,
        'exec_time': exec_time
    }

