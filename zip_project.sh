#!/bin/bash
# Create zip of the project folder (from root of repo)
zip -r /mnt/data/reorder_agent_project.zip . -x '*.git*' -x '__pycache__/*'
echo "Created /mnt/data/reorder_project.zip"
