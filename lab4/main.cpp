#include <iostream>
#include <fstream>
#include <vector>
#include <chrono>
#include <string>
#include <iomanip>
#include <cmath>

using namespace std;

extern "C" void launch_matmul(const double* A, const double* B, double* C, int n, int use_tiled, int blockSize);

int main(int argc, char* argv[]) {
    string inputFile = "input_200.txt";
    if (argc > 1) inputFile = argv[1];

    int blockSize = 16;
    if (argc > 2) blockSize = stoi(argv[2]);

    int use_tiled = 0;
    if (argc > 3) use_tiled = stoi(argv[3]);

    ifstream fin(inputFile);
    if (!fin.is_open()) {
        cerr << "Ошибка: не удалось открыть " << inputFile << endl;
        return 1;
    }

    int n;
    fin >> n;

    vector<double> A(n * n), B(n * n), C_cpu(n * n, 0.0), C_gpu(n * n, 0.0);
    for (int i = 0; i < n * n; ++i) fin >> A[i];
    for (int i = 0; i < n * n; ++i) fin >> B[i];
    fin.close();

    cout << "Запущено CPU умножение для n=" << n << "..." << endl;
    auto start = chrono::steady_clock::now();

    long long operations = 0;
    for (int i = 0; i < n; ++i) {
        for (int k = 0; k < n; ++k) {
            double a_val = A[i * n + k];
            for (int j = 0; j < n; ++j) {
                C_cpu[i * n + j] += a_val * B[k * n + j];
                ++operations;
            }
        }
    }

    auto end = chrono::steady_clock::now();
    auto cpu_duration = chrono::duration_cast<chrono::microseconds>(end - start);

    cout << "Запущено GPU умножение для n=" << n
        << " (block=" << blockSize << ", tiled=" << use_tiled << ")..." << endl;

    auto gstart = chrono::steady_clock::now();
    launch_matmul(A.data(), B.data(), C_gpu.data(), n, use_tiled, blockSize);
    auto gend = chrono::steady_clock::now();
    auto gpu_duration = chrono::duration_cast<chrono::microseconds>(gend - gstart);

    double max_diff = 0.0;
    for (int i = 0; i < n * n; ++i) {
        double diff = fabs(C_cpu[i] - C_gpu[i]);
        if (diff > max_diff) max_diff = diff;
    }
    cout << "Максимальное расхождение CPU vs GPU: " << max_diff << endl;

    string outputFile = "output_" + to_string(n) + "_" + to_string(blockSize) + "_" + to_string(use_tiled) + ".txt";
    ofstream fout(outputFile);
    if (!fout.is_open()) {
        cerr << "Ошибка: не удалось создать " << outputFile << endl;
        return 1;
    }

    fout << n << "\n";
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < n; ++j) {
            fout << fixed << setprecision(6) << C_gpu[i * n + j] << "\t";
        }
        fout << "\n";
    }
    fout.close();

    cout << "exp=4"
        << " n=" << n
        << " block=" << blockSize
        << " tiled=" << use_tiled
        << " cpu_us=" << cpu_duration.count()
        << " gpu_us=" << gpu_duration.count()
        << " speedup=" << (double)cpu_duration.count() / (gpu_duration.count() ? gpu_duration.count() : 1)
        << " ops=" << operations
        << " max_diff=" << max_diff
        << " file=" << outputFile
        << endl;

    return 0;
}