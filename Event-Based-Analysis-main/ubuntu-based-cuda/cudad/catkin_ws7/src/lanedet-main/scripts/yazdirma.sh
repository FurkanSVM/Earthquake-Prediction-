#!/bin/bash

# Path to your image
IMAGE_PATH="output.png"

# Loop indefinitely
while true; do
  # Clear the terminal
  clear
  
  # Display the image using catimg
  catimg -r2 "$IMAGE_PATH"
  
  # Wait for 0.2 seconds
  sleep 0.2
done

