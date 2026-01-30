#!/bin/bash
NAMESPACE="${1:-codebase_b873_app}"
docker build -t "$NAMESPACE" .