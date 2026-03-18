#!/usr/bin/env python3
"""
College Login - Credential Setup
This script securely reads and encrypts your credentials.
"""

import sys
import os
import socket
import hashlib
import base64
from cryptography.fernet import Fernet

def main():
    print()
    print('========================================')
    print('  COLLEGE LOGIN SETUP')
    print('========================================')
    print()
    
    # Get config file path from command line argument
    if len(sys.argv) > 1:
        config_file = sys.argv[1]
    else:
        config_file = 'config.txt'
    
    # Read username
    print('Enter your Username: ', end='', flush=True)
    username = sys.stdin.readline().strip()
    
    if not username:
        print('Error: Username cannot be empty')
        sys.exit(1)
    
    # Read password (visible input for verification)
    print('Enter your Password: ', end='', flush=True)
    password = sys.stdin.readline().strip()
    
    if not password:
        print('Error: Password cannot be empty')
        sys.exit(1)
    
    print()
    print('========================================')
    print('Choose login mode:')
    print('  1. GUI - Opens browser (recommended)')
    print('  2. CLI - Command line only')
    print()
    mode_input = input('Enter choice (1 or 2): ').strip()
    
    if mode_input == '1':
        mode = 'gui'
    else:
        mode = 'cli'
    
    # Get machine ID for encryption and convert to Fernet key
    try:
        computer = socket.gethostname()
        # Use raw digest bytes (not hex string)
        machine_id = hashlib.sha256(computer.encode()).digest()
        fernet_key = base64.urlsafe_b64encode(machine_id)
    except Exception as e:
        print(f'Error generating key: {e}')
        sys.exit(1)
    
    # Encrypt data
    f = Fernet(fernet_key)
    data = f'username={username}\npassword={password}\nmode={mode}'
    encrypted = f.encrypt(data.encode()).decode()
    
    # Write to config file
    with open(config_file, 'w') as out:
        out.write('ENC:' + encrypted)
    
    print()
    print('Configuration saved securely!')
    print()
    print('Run run.bat to login.')

if __name__ == '__main__':
    main()
