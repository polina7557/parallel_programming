import sys
import numpy as np

with open('output.txt', 'r') as f:
    lines = f.read().splitlines()
n = int(lines[0].split()[1])
print(f"Проверяем размер N = {n}")

with open(f'input_{n}.txt', 'r') as f:
    data = f.read().split()

A = np.array(data[1 : 1 + n*n], dtype=float).reshape(n, n)
B = np.array(data[1 + n*n :], dtype=float).reshape(n, n)
C_python = np.dot(A, B)

with open('output.txt', 'r') as f:
    data_cpp = f.read().split()
C_cpp = np.array(data_cpp[-n*n:], dtype=float).reshape(n, n)

if np.allclose(C_python, C_cpp):
    print("Верно. Результаты одинаковые")
else:
    print("Неверно. Результаты разные")