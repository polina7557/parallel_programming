#!/bin/bash
#SBATCH --job-name=lab3
#SBATCH --time=00:10:00
module load intel/mpi4
cd $SLURM_SUBMIT_DIR
srun -n $2 ./lab3 input_$1.txt out_$1_$2.txt > res_$1_$2.out 2> res_$1_$2.err
