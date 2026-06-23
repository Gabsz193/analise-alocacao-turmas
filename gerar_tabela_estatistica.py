import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

def generate_stats_table(mode='fragmented'):
    import os
    out_dir = f'graficos/{mode}'
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)
        
    in_csv = 'resultados_experimentos.csv' if mode == 'fragmented' else 'resultados_experimentos_rigid.csv'
    df = pd.read_csv(in_csv)
    
    methods = df['method'].unique()
    
    metrics = {
        'Taxa de Alocação': 'allocation_rate',
        'Desperdício (Vagas)': 'waste',
        'Tempo Execução (s)': 'exec_time'
    }
    
    results_data = []
    
    for metric_name, col_name in metrics.items():
        # Kruskal-Wallis
        groups = [df[df['method'] == m][col_name].values for m in methods]
        k_stat, k_pval = stats.kruskal(*groups)
        
        # Formatar a significância de forma limpa e acadêmica
        if k_pval < 0.001: 
            k_sig = 'p < 0.001 (***)'
        elif k_pval < 0.01: 
            k_sig = 'p < 0.01 (**)'
        elif k_pval < 0.05: 
            k_sig = 'p < 0.05 (*)'
        else: 
            k_sig = 'Não Sig. (ns)'
        
        # Montar a linha com a coluna simplificada
        row = {
            'Métrica': metric_name,
            'Significância (Kruskal)': k_sig
        }
        
        for m in methods:
            mean_val = df[df['method'] == m][col_name].mean()
            if col_name == 'allocation_rate':
                row[f'{m}'] = f"{mean_val*100:.1f}%"
            elif col_name == 'exec_time':
                row[f'{m}'] = f"{mean_val:.4f}s"
            else:
                row[f'{m}'] = f"{mean_val:.0f}"
                
        results_data.append(row)
        
    df_res = pd.DataFrame(results_data)
    
    # Reordenar colunas
    col_order = ['Métrica'] + list(methods) + ['Significância (Kruskal)']
    df_res = df_res[col_order]
    
    fig, ax = plt.subplots(figsize=(12, 3)) # Tamanho ligeiramente reduzido para a tabela mais enxuta
    ax.axis('tight')
    ax.axis('off')
    
    table = ax.table(cellText=df_res.values, 
                     colLabels=df_res.columns, 
                     cellLoc='center', 
                     loc='center')
    
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1.2, 1.6)
    
    for (row, col), cell in table.get_celld().items():
        if row == 0:
            cell.set_text_props(weight='bold', color='white')
            cell.set_facecolor('#2b5b84')
        else:
            if col == len(df_res.columns) - 1: # Destacar apenas a coluna de significância
                cell.set_facecolor('#e8f4f8')
            else:
                cell.set_facecolor('#f9f9f9')
            
    plt.title(f'Resultados Estatísticos das Técnicas ({mode.capitalize()})', fontweight='bold', pad=20)
    
    plt.savefig(f'{out_dir}/tabela_estatistica.png', dpi=300, bbox_inches='tight')
    print(f"Tabela estatística gerada em {out_dir}/tabela_estatistica.png")

if __name__ == "__main__":
    import sys
    run_mode = sys.argv[1] if len(sys.argv) > 1 else 'fragmented'
    generate_stats_table(mode=run_mode)
