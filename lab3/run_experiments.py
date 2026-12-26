import subprocess
import time
import os

def run_experiment(size, num_procs):
    input_file = f"input_{size}.txt"
    output_file = f"output_{size}_{num_procs}.txt"
    exe_path = "..\\x64\\Release\\lab3.exe"
    cmd = ["mpiexec", "-n", str(num_procs), exe_path, input_file, output_file]

    print(f"Running: {' '.join(cmd)}")
    start_time = time.time()
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        end_time = time.time()

        if result.returncode != 0:
            print(f"ERROR (procs={num_procs}): {result.stderr}")
            return None

        calc_time = 0.0
        for line in result.stdout.split('\n'):
            if "Calculation time" in line:
                try:
                    calc_time = float(line.split(":")[1].strip().split()[0])
                except:
                    pass

        return {
            'size': size,
            'procs': num_procs,
            'calc_time': calc_time,
            'wall_time': end_time - start_time,
            'success': True
        }
    except subprocess.TimeoutExpired:
        print(f"TIMEOUT for size={size}, procs={num_procs}")
        return None
    except FileNotFoundError:
        print("Ошибка: mpiexec не найден. Установлен ли MPI?")
        return None

def main():
    if not os.path.exists("input_200.txt"):
        print("Генерация входных данных...")
        subprocess.run(["python", "generate.py"])

    sizes = [200, 400, 800, 1200, 1600, 2000]
    procs_list = [1, 2, 4, 8]
    results = []

    print("=" * 60)
    print("ЗАПУСК ЭКСПЕРИМЕНТОВ MPI")
    print("=" * 60)

    for size in sizes:
        print(f"\nРазмер матрицы: {size}")
        for p in procs_list:
            res = run_experiment(size, p)
            if res:
                results.append(res)
                print(f"  Procs: {p} | Time: {res['calc_time']:.4f} sec")
            else:
                print(f"  Procs: {p} | FAILED")

    with open("results_mpi.csv", "w") as f:
        f.write("size,procs,calc_time_sec,wall_time_sec\n")
        for r in results:
            f.write(f"{r['size']},{r['procs']},{r['calc_time']:.6f},{r['wall_time']:.6f}\n")

    print("\nРезультаты сохранены в results_mpi.csv")

if __name__ == "__main__":
    main()