import pandas as pd
from data_loader import load_data
from growth_analysis import calculate_growth_rates

rooms, classes = load_data()
growth = calculate_growth_rates()

print(f"Number of Rooms: {len(rooms)}")
print(f"Number of Classes (Turmas): {len(classes)}")
print(f"Keys in first class: {classes[0].keys()}")
print(f"Number of Growth Entries: {len(growth)}")
