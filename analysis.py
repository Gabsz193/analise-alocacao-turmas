import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

def run_analysis(mode='fragmented'):
    out_dir = f'graficos/{mode}'
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)
        
    in_csv = 'resultados_experimentos.csv' if mode == 'fragmented' else 'resultados_experimentos_rigid.csv'
    df = pd.read_csv(in_csv)
    
    # 1. Configurar estilo visual do seaborn
    sns.set_theme(style="whitegrid", palette="Set2")
    
    # Gráfico 1: Boxplot de Tempo de Execução
    plt.figure(figsize=(10, 6))
    sns.boxplot(x='method', y='exec_time', data=df)
    plt.title('Tempo de Execução por Método (Segundos)')
    plt.ylabel('Tempo (s)')
    plt.xlabel('Técnica de Alocação')
    # Escala logarítmica é útil para comparar heurísticas rápidas com ILP
    plt.yscale('log') 
    plt.savefig(f'{out_dir}/boxplot_tempo_execucao.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # Gráfico 2: Taxa de Alocação vs Percentual de Salas
    plt.figure(figsize=(10, 6))
    sns.barplot(x='room_pct', y='allocation_rate', hue='method', data=df, errorbar=None)
    plt.title(f'Taxa de Alocação ({mode.capitalize()})')
    plt.ylabel('Taxa de Alocação (0 a 1)')
    plt.xlabel('Percentual de Salas Disponíveis')
    plt.legend(title='Método')
    plt.savefig(f'{out_dir}/bar_taxa_alocacao.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # Gráfico 3: Boxplot de Desperdício de Capacidade
    plt.figure(figsize=(10, 6))
    sns.boxplot(x='room_pct', y='waste', hue='method', data=df)
    plt.title(f'Desperdício de Capacidade por Escassez ({mode.capitalize()})')
    plt.ylabel('Cadeiras Vazias (Soma)')
    plt.xlabel('Percentual de Salas Disponíveis')
    plt.legend(title='Método')
    plt.savefig(f'{out_dir}/boxplot_desperdicio.png', dpi=300, bbox_inches='tight')
    plt.close()

    # Gráfico 4: Margem de Crescimento Média (avg_slack_pct)
    if 'avg_slack_pct' in df.columns:
        plt.figure(figsize=(10, 6))
        # Converter para porcentagem real para o gráfico (multiplicar por 100)
        df['slack_pct_100'] = df['avg_slack_pct'] * 100
        sns.barplot(x='room_pct', y='slack_pct_100', hue='method', data=df, errorbar=None)
        plt.title(f'Margem de Crescimento de Alunos por Sala ({mode.capitalize()})')
        plt.ylabel('Espaço Extra Médio (%)')
        plt.xlabel('Percentual de Salas Disponíveis')
        plt.legend(title='Método')
        plt.savefig(f'{out_dir}/bar_margem_crescimento.png', dpi=300, bbox_inches='tight')
        plt.close()

    # Gráfico 5: Stress Test - Estouros Projetados (overflow_count)
    if 'overflow_count' in df.columns:
        plt.figure(figsize=(10, 6))
        sns.barplot(x='room_pct', y='overflow_count', hue='method', data=df, errorbar=None)
        plt.title(f'Stress Test: Turmas que Estourariam a Sala no Futuro ({mode.capitalize()})')
        plt.ylabel('Quantidade de Conflitos (Média)')
        plt.xlabel('Percentual de Salas Disponíveis')
        plt.legend(title='Método')
        plt.savefig(f'{out_dir}/bar_estouros_projetados.png', dpi=300, bbox_inches='tight')
        plt.close()

    # Gráfico 6: Desperdício Projetado (projected_waste)
    if 'projected_waste' in df.columns:
        plt.figure(figsize=(10, 6))
        sns.boxplot(x='room_pct', y='projected_waste', hue='method', data=df)
        plt.title(f'Novo Desperdício Projetado (Após Crescimento Histórico) - {mode.capitalize()}')
        plt.ylabel('Cadeiras Vazias Restantes (Soma)')
        plt.xlabel('Percentual de Salas Disponíveis')
        plt.legend(title='Método')
        plt.savefig(f'{out_dir}/boxplot_desperdicio_projetado.png', dpi=300, bbox_inches='tight')
        plt.close()

    # Análise Estatística
    print("\n--- ANÁLISE ESTATÍSTICA ---")
    
    # Kruskal-Wallis Test (K-Value) para Taxa de Alocação
    methods = df['method'].unique()
    groups = [df[df['method'] == m]['allocation_rate'].values for m in methods]
    
    stat, p_val = stats.kruskal(*groups)
    print(f"Teste de Kruskal-Wallis (Taxa de Alocação):\n  Estatística H = {stat:.4f}, p-valor = {p_val:.4e}")
    if p_val < 0.05:
        print("  Resultado: Há diferença estatisticamente significativa entre as taxas de alocação dos métodos.")
    else:
        print("  Resultado: NÃO há diferença estatística significativa nas taxas de alocação.")
        
    print("\n--- Comparações Pareadas (Wilcoxon) para Taxa de Alocação ---")
    # Comparar o ILP (Baseline Exato) com DSATUR (Heurística)
    ilp_data = df[df['method'] == 'ILP']['allocation_rate'].values
    dsatur_data = df[df['method'] == 'DSATUR']['allocation_rate'].values
    bipartite_data = df[df['method'] == 'Bipartite_Matching']['allocation_rate'].values
    
    if len(ilp_data) == len(dsatur_data):
        # Ignorar o caso onde as amostras são 100% idênticas (zeros diff) que gera warning
        diff = ilp_data - dsatur_data
        if not (diff == 0).all():
            w_stat, w_p = stats.wilcoxon(ilp_data, dsatur_data)
            print(f"ILP vs DSATUR (Wilcoxon Signed-Rank):\n  Estatística W = {w_stat}, p-valor = {w_p:.4e}")
        else:
            print("ILP e DSATUR tiveram exatamente a mesma taxa de alocação em todos os testes.")
            
    print("\nGráficos e análises estatísticas concluídas com sucesso.")
    
if __name__ == "__main__":
    import sys
    run_mode = sys.argv[1] if len(sys.argv) > 1 else 'fragmented'
    run_analysis(mode=run_mode)
