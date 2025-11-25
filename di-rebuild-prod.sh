#!/bin/bash

# Stops execution if there is an error.
set -e
# Validates that variables are defined before being used. 
set -u
# Prevents errors in a pipeline from being masked
set -o pipefail

source .env

if [ -z "$APP_VERSION" ]; then 
    echo "APP VERSION is NOT set."; 
    exit 1;
else 
    echo "APP VERSION is set to '$APP_VERSION'"; 
fi

##########################################################
# Stop DSS
##########################################################

echo "Stopping DATA TESTER containers using compose file.";

docker-compose -f docker-compose.yml down
wait

##########################################################
# Removing previous APP images from docker.
##########################################################

echo "Removing from docker the current APP images.";

TESTER_APP=ds2/tester-frontend:$APP_VERSION
if docker image inspect $TESTER_APP >/dev/null 2>&1; then
    echo "Image exists locally"
    docker rmi $TESTER_APP
else
    echo "Image '$IMD_APP' does not exist locally";
fi

TESTER_REST=ds2/tester-backend:$APP_VERSION
if docker image inspect $TESTER_REST >/dev/null 2>&1; then
    echo "Image exists locally"
    docker rmi $TESTER_REST
else
    echo "Image '$TESTER_REST' does not exist locally";
fi

wait

##########################################################
# Building NEW images.
##########################################################

echo "Building NEW images..."

bash di-build-prod.sh

echo "Waiting for the rebuild process to finish..."

wait

##########################################################
# Start DSS
##########################################################
docker-compose -f docker-compose.yml up -d

wait
