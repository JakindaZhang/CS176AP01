#!/usr/bin/env python3

# Include needed libraries. Do _not_ include any libraries not included with
# Python3 (i.e. do not use `pip`).
import socket
import sys

BUFFER_SIZE = 4096
PASSWORD = 'password'

# Parse command-line arguments.
host     = sys.argv[1]
port     = int(sys.argv[2])
username = sys.argv[3]

# Establish a TCP connection with the POP3 server.
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect((host, port))


def recv_until_terminator(sock, terminator):
    data = b''
    while terminator not in data:
        chunk = sock.recv(BUFFER_SIZE)
        if not chunk:
            break
        data += chunk
    return data.decode('utf-8')


def send_command(sock, command):
    sock.sendall((command + '\r\n').encode('utf-8'))


# Read greeting from the server.
data = s.recv(BUFFER_SIZE)
response = data.decode('utf-8')

if not response.startswith('+OK'):
    raise Exception('+OK not received from server.')

# Note: the POP3 spec requires every command to end with \r\n, not just \n.

# Log in with USER and PASS commands.
send_command(s, f'USER {username}')
response = s.recv(BUFFER_SIZE).decode('utf-8')
if not response.startswith('+OK'):
    raise Exception('USER command failed.')

send_command(s, f'PASS {PASSWORD}')
response = s.recv(BUFFER_SIZE).decode('utf-8')
if not response.startswith('+OK'):
    raise Exception('PASS command failed.')


# Get the number of messages with the LIST command.
# Note: the LIST response spans multiple lines and ends with a line
# containing only '.'. Do not assume a fixed number of recv() calls will
# capture the full response — depending on the network, the entire response
# may arrive in a single recv() or be split across several. Accumulate data
# until you have seen the terminator.
send_command(s, 'LIST')
list_response = recv_until_terminator(s, b'\r\n.\r\n')

lines = list_response.splitlines()
if not lines or not lines[0].startswith('+OK'):
    raise Exception('LIST command failed.')

message_count = 0
for line in lines[1:]:
    if line == '.':
        break
    parts = line.split()
    if len(parts) >= 2:
        message_count += 1

# Retrieve and print each message with the RETR command.
# The same caveat about multi-line responses applies here.
# Print messages separated by a line containing only '---'.
for i in range(1, message_count + 1):
    send_command(s, f'RETR {i}')
    retr_response = recv_until_terminator(s, b'\r\n.\r\n')

    lines = retr_response.splitlines()
    if not lines or not lines[0].startswith('+OK'):
        raise Exception(f'RETR {i} failed.')

    message_lines = []
    for line in lines[1:]:
        if line == '.':
            break
        message_lines.append(line)

    print('\n'.join(message_lines))
    print('---')

# Close the socket when finished.
s.close()
