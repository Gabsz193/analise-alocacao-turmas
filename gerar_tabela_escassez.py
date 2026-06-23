import pandas as pd
import matplotlib.pyplot as plt

def generate_scarcity_table(mode='fragmented'):
    import os
    out_dir = f'graficos/{mode}'
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)
        
    in_csv = 'resultados_experimentos.csv' if mode == 'fragmented' else 'resultados_experimentos_rigid.csv'
    df = pd.read_csv(in_csv)
    
    methods = df['method'].unique()
    room_pcts = [1.0, 0.75, 0.5]
    
    results_data = []
    
    for m in methods:
        row = {'Técnica': m}
        for pct in room_pcts:
            subset = df[(df['method'] == m) & (df['room_pct'] == pct)]
            taxa = subset['allocation_rate'].mean() * 100
            desperdicio = subset['waste'].mean()
            
            pct_label = f"{int(pct*100)}% Salas"
            row[f'{pct_label} (Taxa)'] = f"{taxa:.1f}%"
            row[f'{pct_label} (Desperdício)'] = f"{desperdicio:.0f}"
            
        results_data.append(row)
        
    df_res = pd.DataFrame(results_data)
    
    # Criar a imagem da tabela
    fig, ax = plt.subplots(figsize=(14, 2.5))
    ax.axis('tight')
    ax.axis('off')
    
    table = ax.table(cellText=df_res.values, 
                     colLabels=df_res.columns, 
                     cellLoc='center', 
                     loc='center')
    
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1.2, 1.8)
    
    for (row, col), cell in table.get_celld().items():
        if row == 0:
            cell.set_text_props(weight='bold', color='white')
            # Header color
            if col == 0:
                cell.set_facecolor('#2b5b84')
            elif col in [1, 2]:
                cell.set_facecolor('#2ca02c') # Verde (100%)
            elif col in [3, 4]:
                cell.set_facecolor('#ff7f0e') # Laranja (75%)
            else:
                cell.set_facecolor('#d62728') # Vermelho (50%)
        else:
            if col in [1, 2]:
                cell.set_facecolor('#eaf5ea')
            elif col in [3, 4]:
                cell.set_facecolor('#fff2e6')
            elif col in [5, 6]:
                cell.set_facecolor('#faeaea')
            else:
                cell.set_facecolor('#f9f9f9')
            
    plt.title(f'Impacto da Escassez de Salas no Desempenho ({mode.capitalize()})', fontweight='bold', pad=20)
    
    plt.savefig(f'{out_dir}/tabela_escassez.png', dpi=300, bbox_inches='tight')
    print(f"Tabela de escassez gerada em {out_dir}/tabela_escassez.png")

if __name__ == "__main__":
    import sys
    run_mode = sys.argv[1] if len(sys.argv) > 1 else 'fragmented'
    generate_scarcity_table(mode=run_mode)
