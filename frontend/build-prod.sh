#!/bin/bash

# Stops execution if there is an error.
set -e
# Validates that variables are defined before being used. 
set -u
# Prevents errors in a pipeline from being masked
set -o pipefail

source ../.env

if [ -z "$APP_VERSION" ]; then 
	echo "APP VERSION is NOT set."; 
	exit 1;
else 
	echo "APP Version is set to '$APP_VERSION'"; 
fi

docker build -f DockerfileProd -t ds2/tester-frontend:$APP_VERSION .
