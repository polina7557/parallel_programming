import random

def main():
    random.seed(42)

    sizes = [200, 400, 800, 1200, 1600, 2000]

    for size in sizes:
        filename = f"input_{size}.txt"
        print(f"Генерация {filename} ({size}x{size})...")

        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"{size}\n")

            for _ in range(2 * size):
                row = ' '.join(str(random.randint(0, 9)) for _ in range(size))
                f.write(row + '\n')

        print(f"Файл {filename} создан!")

if __name__ == "__main__":
    main()