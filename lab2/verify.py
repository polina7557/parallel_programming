import numpy as np
import sys

def read_matrix_from_file(filename):
    with open(filename, 'r') as f:
        n = int(f.readline())
        A = []
        for i in range(n):
            row = list(map(float, f.readline().split()))
            A.append(row)
        B = []
        for i in range(n):
            row = list(map(float, f.readline().split()))
            B.append(row)
    return np.array(A), np.array(B), n

def read_result_matrix(filename):
    with open(filename, 'r') as f:
        lines = f.readlines()
        
        matrix_lines = lines[4:]
        matrix = []
        for line in matrix_lines:
            if line.strip():
                row = list(map(float, line.split()))
                matrix.append(row)
    return np.array(matrix)

def verify(input_file, output_file):
    A, B, n = read_matrix_from_file(input_file)
    C_computed = read_result_matrix(output_file)
    
    C_expected = A @ B
    
    max_error = np.max(np.abs(C_computed - C_expected))
    
    print(f"Размер матрицы: {n}x{n}")
    print(f"Максимальная ошибка: {max_error:.10f}")
    
    if max_error < 1e-6:
        print("✓ Результат ВЕРНЫЙ")
        return True
    else:
        print("✗ Результат НЕВЕРНЫЙ")
        return False

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Использование: python verify.py <input_file> <output_file>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    success = verify(input_file, output_file)
    sys.exit(0 if success else 1)