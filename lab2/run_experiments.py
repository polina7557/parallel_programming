import subprocess
import time
import os

def run_experiment(size, threads):
    input_file = f"input_{size}.txt"
    output_file = f"output_{size}_{threads}.txt"
    
    start_time = time.time()
    result = subprocess.run(
        ["..\\x64\\Release\\lab2.exe", input_file, output_file, str(threads)],
        capture_output=True,
        text=True
    )
    end_time = time.time()
    
    if result.returncode != 0:
        print(f"Ошибка при размере {size}, потоки {threads}:")
        print(result.stderr)
        return None
    
    program_time = "0"
    for line in result.stdout.split('\n'):
        if "Time:" in line:
            program_time = line.split("Time:")[1].strip().split()[0]
            break
    
    verify_result = subprocess.run(
        ["python", "verify.py", input_file, output_file],
        capture_output=True,
        text=True
    )
    
    is_correct = "ВЕРНЫЙ" in verify_result.stdout
    
    return {
        'size': size,
        'threads': threads,
        'time_mks': int(program_time),
        'time_sec': (end_time - start_time),
        'correct': is_correct
    }

def main():
    print("Генерация тестовых матриц...")
    subprocess.run(["python", "generate.py"])
    print()
    
    sizes = [200, 400, 800, 1200, 1600, 2000]
    threads_list = [1, 2, 4, 8]
    
    results = []
    
    print("Запуск экспериментов...")
    print("=" * 70)
    
    for size in sizes:
        print(f"\nРазмер матрицы: {size}x{size}")
        print("-" * 70)
        
        for threads in threads_list:
            result = run_experiment(size, threads)
            
            if result:
                results.append(result)
                status = "✓" if result['correct'] else "✗"
                print(f"{status} Потоки: {threads:2d} | Время программы: {result['time_mks']:>10} мкс | "
                      f"Общее время: {result['time_sec']:.3f} сек")
    
    with open("results.csv", "w") as f:
        f.write("size,threads,time_mks,time_sec,correct\n")
        for r in results:
            f.write(f"{r['size']},{r['threads']},{r['time_mks']},{r['time_sec']:.6f},{r['correct']}\n")
    
    print("\n" + "=" * 70)
    print("Результаты сохранены в results.csv")
    print("Готово!")

if __name__ == "__main__":
    main()