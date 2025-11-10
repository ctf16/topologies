# SSH Hopper

This project is a very simple containerized SSH hopping network that runs inside Docker and leverages [OpenSSH v10](https://cdn.openbsd.org/pub/OpenBSD/OpenSSH/portable/openssh-10.0p1.tar.gz) to enforce post-quantum SSH connections. 

## Prerequisites

## Usage

### Starting the hosts

This project comes with a Python script that starts up the specified number of SSH host containers using a consistent naming and port assigning format. It also features a teardown utility that removes all host keys. 

The `start_hosts.py` script abstracts and automates the host startup and key generation and distribution to start up any number of SSH hosts. The startup script has two runtime flags:
- `-n X`: runs startup with X number of hosts 
- `--teardown`: orchestrates teardown of containers and networks

The startup script must be run using Python3 as follows:

```
python3 start_hosts.py [-FLAGS] [ARGS]
```

### Using the hosts

The project also comes with a Python client that streamlines the SSH hopping process into an easy-to-use, text-based interface. 

To use the client, run the script using Python3 and follow the provided instructions.

```
python3 hop_client.py
```

### Debloating the tree

The project features a cleanup script that simply removes temporary/runtime files, like the host keys
