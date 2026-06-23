import sys
import argparse
import logging
from experiments import run_experiments
from analysis import run_analysis

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(message)s',
        handlers=[
            logging.FileHandler("execucao.log"),
            logging.StreamHandler(sys.stdout)
        ]
    )

def generate_synthesis():
    # Removido para evitar sobrescrever a versão rica gerada
    pass

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Executa a pipeline completa do trabalho de Timetabling.')
    parser.add_argument('--seeds', type=int, default=3, help='Número de recortes (seeds) por cenário')
    parser.add_argument('--mode', type=str, default='fragmented', choices=['fragmented', 'rigid'], help='Modo de alocação: fragmented ou rigid')
    args = parser.parse_args()
    
    n_seeds = args.seeds
    run_mode = args.mode
    
    setup_logging()
    
    logging.info(f"Iniciando a bateria de experimentos ({run_mode}) com {n_seeds} recortes (seeds)...")
    run_experiments(num_seeds=n_seeds, mode=run_mode)
    
    logging.info("Experimentos concluídos. Iniciando análises estatísticas e geração de gráficos...")
    run_analysis(mode=run_mode)
    
    from gerar_tabela_estatistica import generate_stats_table
    generate_stats_table(mode=run_mode)
    
    from gerar_tabela_escassez import generate_scarcity_table
    generate_scarcity_table(mode=run_mode)

    logging.info(f"Processo mestre concluído com sucesso ({run_mode})!")
