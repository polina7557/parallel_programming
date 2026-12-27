#include <cuda_runtime.h>
#include <stdio.h>

#define TILE_SIZE 16

__global__ void matmul_kernel(const double* A, const double* B, double* C, int n) {
    int row = blockIdx.y * blockDim.y + threadIdx.y;
    int col = blockIdx.x * blockDim.x + threadIdx.x;

    if (row < n && col < n) {
        double sum = 0.0;
        for (int k = 0; k < n; k++) {
            sum += A[row * n + k] * B[k * n + col];
        }
        C[row * n + col] = sum;
    }
}

__global__ void matmul_tiled(const double* A, const double* B, double* C, int n) {
    __shared__ double tileA[TILE_SIZE][TILE_SIZE];
    __shared__ double tileB[TILE_SIZE][TILE_SIZE];

    int row = blockIdx.y * TILE_SIZE + threadIdx.y;
    int col = blockIdx.x * TILE_SIZE + threadIdx.x;
    double sum = 0.0;

    for (int t = 0; t < (n + TILE_SIZE - 1) / TILE_SIZE; t++) {
        int a_col = t * TILE_SIZE + threadIdx.x;
        int b_row = t * TILE_SIZE + threadIdx.y;

        tileA[threadIdx.y][threadIdx.x] = 
            (row < n && a_col < n) ? A[row * n + a_col] : 0.0;
        tileB[threadIdx.y][threadIdx.x] = 
            (b_row < n && col < n) ? B[b_row * n + col] : 0.0;

        __syncthreads(); // Синхронизация перед вычислениями

        for (int k = 0; k < TILE_SIZE; k++) {
            sum += tileA[threadIdx.y][k] * tileB[k][threadIdx.x];
        }

        __syncthreads();
    }

    if (row < n && col < n) {
        C[row * n + col] = sum;
    }
}

// Обёртка для вызова из main.cpp
extern "C" void launch_matmul(const double* A, const double* B, double* C, int n, int use_tiled, int blockSize) {
    size_t bytes = n * n * sizeof(double);
    double *d_A, *d_B, *d_C;
    cudaMalloc(&d_A, bytes);
    cudaMalloc(&d_B, bytes);
    cudaMalloc(&d_C, bytes);

    cudaMemcpy(d_A, A, bytes, cudaMemcpyHostToDevice);
    cudaMemcpy(d_B, B, bytes, cudaMemcpyHostToDevice);

    dim3 block(blockSize, blockSize);
    dim3 grid((n + block.x - 1) / block.x, (n + block.y - 1) / block.y);

    if (use_tiled) {
        // tiled работает с TILE_SIZE=16, поэтому blockSize должен быть 16
        matmul_tiled<<<grid, block>>>(d_A, d_B, d_C, n);
    } else {
        matmul_kernel<<<grid, block>>>(d_A, d_B, d_C, n);
    }

    cudaDeviceSynchronize();
    cudaMemcpy(C, d_C, bytes, cudaMemcpyDeviceToHost);

    cudaFree(d_A);
    cudaFree(d_B);
    cudaFree(d_C);
}