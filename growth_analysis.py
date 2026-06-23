import pandas as pd

def calculate_growth_rates(filepath='OfertadisciplinasFT2022a2026.xls'):
    df = pd.read_excel(filepath)
    df = df.sort_values(by=['CODISC', 'ANO', 'SEMESTRE'])
    
    growth_dict = {}
    
    for codisc, group in df.groupby('CODISC'):
        # Remove empty values
        group = group.dropna(subset=['QTDMAT'])
        if len(group) < 2:
            growth_dict[codisc] = 0.0
            continue
            
        first_val = group['QTDMAT'].iloc[0]
        last_val = group['QTDMAT'].iloc[-1]
        n = len(group)
        
        # Média de alunos ganhos/perdidos por semestre de oferta
        avg_growth = (last_val - first_val) / (n - 1)
        growth_dict[codisc] = avg_growth
        
    return growth_dict

if __name__ == '__main__':
    rates = calculate_growth_rates()
    # Print top 5 growing
    sorted_rates = sorted(rates.items(), key=lambda x: x[1], reverse=True)
    print("Top growing classes:", sorted_rates[:5])
