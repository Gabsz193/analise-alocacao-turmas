import pandas as pd
import numpy as np
import re

def parse_hours(time_str):
    """
    Parses a string like '14h-16h', '08h - 10h', '08h-12h; 14h-18h'
    Returns a list of hour blocks, e.g. ['08', '09', '14', '15']
    Simplified: we split by ';' and then by '-' to get start and end,
    and generate hourly slots.
    """
    if pd.isna(time_str) or time_str == '-':
        return []
    
    slots = []
    # Clean the string
    time_str = str(time_str).replace(' ', '').lower()
    
    # Sometimes it's like '08h-12h;14h-18h'
    parts = time_str.split(';')
    for part in parts:
        # Match pattern like '14h-16h' or '14-16'
        match = re.search(r'(\d{1,2})h?-(\d{1,2})h?', part)
        if match:
            start = int(match.group(1))
            end = int(match.group(2))
            # Generate hourly slots
            for h in range(start, end):
                slots.append(f"{h:02d}")
    return slots

def load_data(filepath_ft='dataset_salas_ft.csv', filepath_salas='dataset_salas.csv'):
    """
    Carrega e formata os dados.
    Retorna a lista de turmas (com horários necessários) e salas.
    """
    df_ft = pd.read_csv(filepath_ft)
    
    # Remover turmas sem código ou disciplina
    df_ft = df_ft.dropna(subset=['CODISC', 'CODTUR'])
    
    classes = []
    # Usaremos um dicionário para inferir a capacidade da sala pelo histórico
    room_inferred_capacity = {}
    
    for idx, row in df_ft.iterrows():
        class_id = f"{row['CODISC']}_{row['CODTUR']}_{idx}" # Unique ID
        try:
            cap = float(row['CAPMAXTUR']) if not pd.isna(row['CAPMAXTUR']) else 30.0
        except ValueError:
            cap = 30.0
        
        local_atual = row['LOCAL (COPEN-FT)']
        if not pd.isna(local_atual):
            if local_atual not in room_inferred_capacity:
                room_inferred_capacity[local_atual] = cap
            else:
                room_inferred_capacity[local_atual] = max(room_inferred_capacity[local_atual], cap)
                
        # Extract schedule slots
        time_slots = []
        days = {'2A': 'Mon', '3A': 'Tue', '4A': 'Wed', '5A': 'Thu', '6A': 'Fri'}
        for day_col, day_name in days.items():
            if day_col in row and not pd.isna(row[day_col]):
                hours = parse_hours(row[day_col])
                for h in hours:
                    time_slots.append(f"{day_name}_{h}")
                    
        # Só considerar turmas que têm algum horário definido
        if time_slots:
            classes.append({
                'id': class_id,
                'capacity': cap,
                'slots': time_slots,
                'original_room': local_atual
            })
            
    # Load rooms
    df_salas = pd.read_csv(filepath_salas)
    df_salas = df_salas.dropna(subset=['LOCAL'])
    rooms = []
    for _, row in df_salas.iterrows():
        room_name = row['LOCAL']
        cap = room_inferred_capacity.get(room_name, 50) # default 50 se não houver histórico
        rooms.append({
            'id': room_name,
            'capacity': cap
        })
        
    return classes, rooms

if __name__ == "__main__":
    classes, rooms = load_data()
    print(f"Total turmas: {len(classes)}")
    print(f"Total salas: {len(rooms)}")
    if classes:
        print("Sample turma:", classes[0])
    if rooms:
        print("Sample sala:", rooms[0])
