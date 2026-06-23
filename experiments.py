import random
import pandas as pd
from data_loader import load_data
from algorithms import dsatur_heuristic, bipartite_matching, max_flow_min_cost, ilp_allocation, dsatur_heuristic_rigid, ilp_allocation_rigid, bipartite_matching_rigid, max_flow_min_cost_rigid
from growth_analysis import calculate_growth_rates

def run_experiments(num_seeds=3, mode='fragmented'):
    classes, rooms = load_data()
    growth_rates = calculate_growth_rates('OfertadisciplinasFT2022a2026.xls')
    
    # Define os percentuais para corte de recursos
    room_percentages = [1.0, 0.75, 0.50]
    class_percentages = [1.0] # Focar em diminuir salas para gerar escassez
    
    # Gerar N seeds aleatórias (ou sequenciais para reprodutibilidade)
    seeds = [42 + i for i in range(num_seeds)]
    
    if mode == 'fragmented':
        algorithms = [
            dsatur_heuristic,
            bipartite_matching,
            max_flow_min_cost,
            ilp_allocation
        ]
        out_csv = 'resultados_experimentos.csv'
    else:
        algorithms = [
            dsatur_heuristic_rigid,
            bipartite_matching_rigid,
            max_flow_min_cost_rigid,
            ilp_allocation_rigid
        ]
        out_csv = 'resultados_experimentos_rigid.csv'
        
    results = []
    
    for r_pct in room_percentages:
        for c_pct in class_percentages:
            for seed in seeds:
                print(f"Running Experiment - Rooms: {r_pct*100}%, Classes: {c_pct*100}%, Seed: {seed}")
                
                random.seed(seed)
                
                # Sample rooms
                num_rooms = int(len(rooms) * r_pct)
                sampled_rooms = random.sample(rooms, num_rooms)
                
                # Sample classes
                num_classes = int(len(classes) * c_pct)
                # To make it interesting, we shuffle the classes to test heuristic robustness
                sampled_classes = random.sample(classes, num_classes)
                
                for algo in algorithms:
                    try:
                        res = algo(sampled_classes, sampled_rooms)
                        
                        # POST-PROCESSING FOR OVERFLOW STRESS TEST
                        room_dict = {r['id']: r for r in sampled_rooms}
                        c_dict = {c['id']: c for c in sampled_classes}
                        alloc_map = res.get('allocation_map', {})
                        
                        overflow_count = 0
                        projected_waste = 0
                        
                        for c_id, r_ids in alloc_map.items():
                            cls = c_dict[c_id]
                            codisc = c_id.split('_')[0]
                            expected_growth = growth_rates.get(codisc, 0.0)
                            
                            # Only apply growth if positive (don't shrink classes to be conservative)
                            growth_val = max(0, expected_growth)
                            projected_size = cls['capacity'] + growth_val
                            
                            for r_id in r_ids:
                                room_cap = room_dict[r_id]['capacity']
                                if projected_size > room_cap:
                                    overflow_count += 1
                                projected_waste += (room_cap - projected_size)
                        
                        res['overflow_count'] = overflow_count
                        res['projected_waste'] = projected_waste
                        
                        if 'allocation_map' in res:
                            del res['allocation_map']
                            
                        res['room_pct'] = r_pct
                        res['class_pct'] = c_pct
                        res['seed'] = seed
                        results.append(res)
                    except Exception as e:
                        print(f"Error in {algo.__name__}: {e}")
                        
    df_results = pd.DataFrame(results)
    
    # Save assignment logs and drop it from df for clean csv
    if 'assignment' in df_results.columns:
        df_results = df_results.drop(columns=['assignment'])
        
    df_results.to_csv(out_csv, index=False)
    print(f"Experiments completed. Results saved to {out_csv}")

if __name__ == "__main__":
    import sys
    n_seeds = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    run_mode = sys.argv[2] if len(sys.argv) > 2 else 'fragmented'
    run_experiments(num_seeds=n_seeds, mode=run_mode)
