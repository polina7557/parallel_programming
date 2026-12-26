import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.family'] = 'DejaVu Sans'

df = pd.read_csv('results_mpi.csv')

plt.figure(figsize=(12, 5))
for size in df['size'].unique():
    subset = df[df['size'] == size]
    plt.plot(subset['procs'], subset['calc_time'], marker='o', label=f'N={size}')
plt.xlabel('Количество процессов')
plt.ylabel('Время выполнения (сек)')
plt.title('MPI: Время умножения матриц vs число процессов')
plt.legend()
plt.grid(True)
plt.savefig('time_vs_procs_mpi.png', dpi=150, bbox_inches='tight')
plt.show()

plt.figure(figsize=(12, 5))
for size in df['size'].unique():
    subset = df[df['size'] == size].copy()
    base_time = subset[subset['procs'] == 1]['calc_time'].values[0]
    subset['speedup'] = base_time / subset['calc_time']
    plt.plot(subset['procs'], subset['speedup'], marker='s', label=f'N={size}')

max_procs = df['procs'].max()
plt.plot(range(1, max_procs + 1), range(1, max_procs + 1), 'k--', alpha=0.5, label='Идеальное')
plt.xlabel('Количество процессов')
plt.ylabel('Ускорение (T1/Tp)')
plt.title('MPI: Ускорение параллельного умножения матриц')
plt.legend()
plt.grid(True)
plt.savefig('speedup_mpi.png', dpi=150, bbox_inches='tight')
plt.show()

print("Графики сохранены: time_vs_procs_mpi.png, speedup_mpi.png")