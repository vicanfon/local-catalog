#!/bin/bash

# Stops execution if there is an error.
set -e
# Validates that variables are defined before being used. 
set -u
# Prevents errors in a pipeline from being masked
set -o pipefail

source .env

# Building the ds2-tester-backend image
echo "Building the ds2-tester-backend image..."
cd ./backend

bash dev-build.sh

cd ..

echo "Waiting for the process to finish..."

wait

# Building the ds2-tester-frontend image
echo "Building the ds2-tester-frontend image..."
cd ./frontend

bash dev-build.sh

cd ..

echo "Waiting for the process to finish..."

wait
