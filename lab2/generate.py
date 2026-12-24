import random

def generate_matrix_file(filename, size):
    with open(filename, "w") as f:
        f.write(f"{size}\n")
        
        # Матрица A
        for _ in range(size):
            f.write(' '.join(str(random.randint(0, 9)) for _ in range(size)) + '\n')
        
        # Матрица B
        for _ in range(size):
            f.write(' '.join(str(random.randint(0, 9)) for _ in range(size)) + '\n')
    
    print(f"Файл {filename} создан! Размер: {size}x{size}")

sizes = [200, 400, 800, 1200, 1600, 2000]

for size in sizes:
    generate_matrix_file(f"input_{size}.txt", size)