#!/bin/sh

echo "-----------------------------------------------------------"
echo "---------- Cleaning SSH Hopper Project Directory ----------"
echo "-----------------------------------------------------------"

echo "----- Removing Host Keys -----"
rm -rf host_keys
echo "" > ~/.ssh/known_hosts
echo "----- Host Keys Removed -----"
