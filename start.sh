#!/bin/bash
# Inicia telegram.py em background
python3 api/telegram.py &
# Inicia main.py
python3 api/main.py

