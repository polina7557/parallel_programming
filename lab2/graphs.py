import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.family'] = 'DejaVu Sans'

df = pd.read_csv('results.csv')

# График 1: Время vs Потоки (для каждого размера)
plt.figure(figsize=(12, 5))
for size in df['size'].unique():
    subset = df[df['size'] == size]
    plt.plot(subset['threads'], subset['time_mks'], marker='o', label=f'N={size}')

plt.xlabel('Количество потоков')
plt.ylabel('Время выполнения (мкс)')
plt.title('Зависимость времени умножения матриц от числа потоков')
plt.legend()
plt.grid(True)
plt.savefig('time_vs_threads.png', dpi=150, bbox_inches='tight')
plt.show()

# График 2: Ускорение (Speedup)
plt.figure(figsize=(12, 5))
for size in df['size'].unique():
    subset = df[df['size'] == size].copy()
    base_time = subset[subset['threads'] == 1]['time_mks'].values[0]
    subset['speedup'] = base_time / subset['time_mks']
    plt.plot(subset['threads'], subset['speedup'], marker='s', label=f'N={size}')

max_threads = df['threads'].max()
plt.plot(range(1, max_threads + 1), range(1, max_threads + 1), 'k--', alpha=0.5, label='Идеальное')

plt.xlabel('Количество потоков')
plt.ylabel('Ускорение (T1/Tp)')
plt.title('Ускорение параллельного умножения матриц')
plt.legend()
plt.grid(True)
plt.savefig('speedup.png', dpi=150, bbox_inches='tight')
plt.show()

print("Графики сохранены: time_vs_threads.png, speedup.png")