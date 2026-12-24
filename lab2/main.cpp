#include <iostream>
#include <vector>
#include <chrono>
#include <fstream>
#include <omp.h>
using namespace std;

void print_matrix(const vector<vector<double>>& M, int size)
{
	for (int i = 0; i < size; i++)
	{
		for (int j = 0; j < size; j++)
		{
			cout << M[i][j] << "\t";
		}
		cout << endl;
	}
	cout << endl;
}

long long operations = 0;

vector<vector<double>> multiply_matrices(const vector<vector<double>>& A, const vector<vector<double>>& B, int size, long long& operations)
{
	vector<vector<double>> C;
	for (int i = 0; i < size; i++)
	{
		vector<double> str(size, 0);
		C.push_back(str);
	}

#pragma omp parallel for collapse(2)
	for (int i = 0; i < size; i++)
	{
		for (int j = 0; j < size; j++)
		{
			double sum = 0;
			for (int k = 0; k < size; k++)
			{
				sum += A[i][k] * B[k][j];
				operations++;
			}
			C[i][j] = sum;
		}
	}

	return C;
}

int main(int argc, char* argv[])
{
	string inputFile = "input.txt";
	string outputFile = "output.txt";
	int numThreads = 1;

	// Парсинг аргументов командной строки
	if (argc >= 2) inputFile = argv[1];
	if (argc >= 3) outputFile = argv[2];
	if (argc >= 4) numThreads = atoi(argv[3]);

	ifstream input;
	input.open(inputFile);

	if (!input.is_open())
	{
		cout << "The file was not found: " << inputFile << endl;
		return 1;
	}

	int n;
	input >> n;

	vector<vector<double>> A(n, vector<double>(n, 0));
	vector<vector<double>> B(n, vector<double>(n, 0));

	for (int i = 0; i < n; i++)
	{
		for (int j = 0; j < n; j++)
		{
			input >> A[i][j];
		}
	}

	for (int i = 0; i < n; i++)
	{
		for (int j = 0; j < n; j++)
		{
			input >> B[i][j];
		}
	}

	omp_set_num_threads(numThreads);

	auto start = chrono::steady_clock::now();
	vector<vector<double>> C = multiply_matrices(A, B, n, operations);
	auto end = chrono::steady_clock::now();
	chrono::microseconds duration = chrono::duration_cast<chrono::microseconds>(end - start);

	ofstream output;
	output.open(outputFile);

	output << "Size: " << n << endl;
	output << "Threads: " << numThreads << endl;
	output << "Volume of work: " << operations << endl;
	output << "Execution time: " << duration.count() << " mks" << endl << endl;

	for (int i = 0; i < n; i++)
	{
		for (int j = 0; j < n; j++)
		{
			output << C[i][j] << "\t";
		}
		output << endl;
	}

	output.close();
	input.close();

	cout << "Size: " << n << ", Threads: " << numThreads
		<< ", Time: " << duration.count() << " mks" << endl;

	return 0;
}