import random

random.seed(42)
SIZES = [200, 400, 800, 1200, 1600, 2000]

for N in SIZES:
    with open(f'input_{N}.txt', 'w') as f:
        f.write(f'{N}\n')
        # матрица A
        for _ in range(N):
            f.write(' '.join(f'{random.random():.6f}' for _ in range(N)) + '\n')
        # матрица B
        for _ in range(N):
            f.write(' '.join(f'{random.random():.6f}' for _ in range(N)) + '\n')
    print(f'input_{N}.txt создан (две матрицы {N}x{N})')
