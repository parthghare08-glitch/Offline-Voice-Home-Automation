#!/bin/bash

echo "Installing dependencies..."

sudo apt update

sudo apt install python3-pip portaudio19-dev -y

pip3 install -r requirements.txt

echo "Installation Complete!"