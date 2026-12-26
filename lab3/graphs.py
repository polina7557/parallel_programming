import csv, matplotlib.pyplot as plt

data = {}
with open('results_mpi.csv') as f:
    r = csv.DictReader(f)
    for row in r:
        size, procs, t = int(row['size']), int(row['procs']), float(row['time'])
        data.setdefault(size, {})[procs] = t

sizes = sorted(data)
proc_list = sorted(data[sizes[0]])

# График 1: время от размера матрицы (линия на каждый процесс)
plt.figure(figsize=(8,5))
for p in proc_list:
    xs = [s for s in sizes]
    ys = [data[s][p] for s in sizes]
    plt.plot(xs, ys, marker='o', label=f'{p} proc')
plt.xlabel('Размер матрицы N')
plt.ylabel('Время, сек')
plt.title('Время умножения матриц (MPI, кластер)')
plt.legend(); plt.grid(True)
plt.savefig('time_vs_size.png', dpi=150)

# График 2: ускорение (speedup) от числа процессов (линия на каждый размер)
plt.figure(figsize=(8,5))
for s in sizes:
    base = data[s][1]
    xs = proc_list
    ys = [base / data[s][p] for p in proc_list]
    plt.plot(xs, ys, marker='s', label=f'N={s}')
plt.xlabel('Число процессов')
plt.ylabel('Ускорение (T1 / TN)')
plt.title('Ускорение MPI-версии')
plt.legend(); plt.grid(True)
plt.savefig('speedup.png', dpi=150)

print('Готово: time_vs_size.png, speedup.png')
