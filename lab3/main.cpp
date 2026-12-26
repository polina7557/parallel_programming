#include <mpi.h>
#include <iostream>
#include <vector>
#include <fstream>
#include <string>
#include <cmath>
using namespace std;

void readMatrix(const string& filename, vector<double>& mat, int& n) {
    ifstream file(filename);
    if (!file.is_open()) {
        cerr << "Error opening file: " << filename << endl;
        MPI_Abort(MPI_COMM_WORLD, 1);
    }
    file >> n;
    mat.resize(n * n);
    for (int i = 0; i < n * n; ++i) file >> mat[i];
    file.close();
}

void writeMatrix(const string& filename, const vector<double>& mat, int n) {
    ofstream file(filename);
    file << n << endl;
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < n; ++j) file << mat[i * n + j] << "\t";
        file << endl;
    }
    file.close();
}

int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);

    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    string inputFile = "input.txt";
    string outputFile = "output.txt";
    if (argc > 1) inputFile = argv[1];
    if (argc > 2) outputFile = argv[2];

    int n = 0;
    vector<double> A, B, C_local, C_global;
    double start_time, end_time;

    if (rank == 0) {
        readMatrix(inputFile, A, n);
        vector<double> B_full(n * n);
        ifstream fileB(inputFile);
        fileB >> n;
        for (int i = 0; i < n * n; ++i) { double tmp; fileB >> tmp; }
        for (int i = 0; i < n * n; ++i) fileB >> B_full[i];
        fileB.close();
        B = B_full;
        C_global.resize(n * n, 0.0);
        cout << "Master started. Matrix size: " << n << "x" << n
            << ", Processes: " << size << endl;
    }

    MPI_Bcast(&n, 1, MPI_INT, 0, MPI_COMM_WORLD);

    if (rank != 0) B.resize(n * n);
    MPI_Bcast(B.data(), n * n, MPI_DOUBLE, 0, MPI_COMM_WORLD);

    int rows_per_proc = n / size;
    int remainder = n % size;
    int my_start_row = rank * rows_per_proc + min(rank, remainder);
    int my_rows = rows_per_proc + (rank < remainder ? 1 : 0);

    vector<double> A_local(my_rows * n);
    vector<double> C_local(my_rows * n, 0.0);

    if (rank == 0) {
        for (int i = 0; i < my_rows; ++i)
            for (int j = 0; j < n; ++j)
                A_local[i * n + j] = A[(my_start_row + i) * n + j];

        for (int p = 1; p < size; ++p) {
            int p_start = p * rows_per_proc + min(p, remainder);
            int p_rows = rows_per_proc + (p < remainder ? 1 : 0);
            vector<double> send_buf(p_rows * n);
            for (int i = 0; i < p_rows; ++i)
                for (int j = 0; j < n; ++j)
                    send_buf[i * n + j] = A[(p_start + i) * n + j];
            MPI_Send(send_buf.data(), p_rows * n, MPI_DOUBLE, p, 0, MPI_COMM_WORLD);
        }
    }
    else {
        MPI_Recv(A_local.data(), my_rows * n, MPI_DOUBLE, 0, 0, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
    }

    MPI_Barrier(MPI_COMM_WORLD);
    if (rank == 0) start_time = MPI_Wtime();

    for (int i = 0; i < my_rows; ++i) {
        for (int j = 0; j < n; ++j) {
            double sum = 0.0;
            for (int k = 0; k < n; ++k)
                sum += A_local[i * n + k] * B[k * n + j];
            C_local[i * n + j] = sum;
        }
    }

    double local_time = MPI_Wtime() - (rank == 0 ? start_time : 0);
    double max_time;
    MPI_Reduce(&local_time, &max_time, 1, MPI_DOUBLE, MPI_MAX, 0, MPI_COMM_WORLD);

    if (rank == 0) {
        for (int i = 0; i < my_rows; ++i)
            for (int j = 0; j < n; ++j)
                C_global[(my_start_row + i) * n + j] = C_local[i * n + j];

        for (int p = 1; p < size; ++p) {
            int p_start = p * rows_per_proc + min(p, remainder);
            int p_rows = rows_per_proc + (p < remainder ? 1 : 0);
            vector<double> recv_buf(p_rows * n);
            MPI_Recv(recv_buf.data(), p_rows * n, MPI_DOUBLE, p, 0, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
            for (int i = 0; i < p_rows; ++i)
                for (int j = 0; j < n; ++j)
                    C_global[(p_start + i) * n + j] = recv_buf[i * n + j];
        }

        end_time = MPI_Wtime();
        double total_time = end_time - start_time;
        cout << "Calculation time (max across procs): " << max_time << " sec" << endl;
        cout << "Total wall time: " << total_time << " sec" << endl;
        writeMatrix(outputFile, C_global, n);
    }
    else {
        MPI_Send(C_local.data(), my_rows * n, MPI_DOUBLE, 0, 0, MPI_COMM_WORLD);
    }

    MPI_Finalize();
    return 0;
}