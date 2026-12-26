#!/bin/bash
for SIZE in 200 400 800 1200 1600 2000; do
  for NP in 1 2 4 8; do
    sbatch --ntasks=$NP job.sh $SIZE $NP
  done
done
