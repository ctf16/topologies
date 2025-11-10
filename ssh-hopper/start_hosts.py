import argparse
import subprocess
import os
from pathlib import Path

KNOWN_HOSTS = Path.home() / ".ssh" / "known_hosts"

def build_image():
    print(f"[+] Building latest pqssh-server image...")
    subprocess.run([
        "docker", "build", "-t", "pqssh-server:latest", "server/" 
        ], check=True)
    print("[+] Build complete.\n")

def start_hosts(count):
    base_port = 2222

    subprocess.run(["mkdir", "-p", "host_keys"])

    result = subprocess.run([
        "docker", "network", "ls", "--filter", "name=ssh-net", "--format", "{{.Name}}"
    ], capture_output=True, text=True)
    if "ssh-net" not in result.stdout.split():
        print(f"[+] Creating network ssh-net...")
        subprocess.run(["docker", "network", "create", "ssh-net"], check=True)
    else:
        print(f"[i] Network ssh-net already exists")

    for i in range(count):
        name = f"ssh-host{i+1}"
        port = base_port + i

        host = Path(f"host_keys/host{i+1}")
        if not host.is_dir():
            # host key directory does not exist yet for that host
            print(f"Creating host_keys/host{i+1}...")

            subprocess.run(["mkdir", "-p", f"host_keys/host{i+1}"])
            subprocess.run([
                "ssh-keygen", "-t", "ed25519",
                "-f", f"host_keys/host{i+1}/ssh_host_ed25519_key",
                "-N", ""
            ], check=True)

        print(f"\n[+] Launching {name} on port {port}")
        vol = os.path.expanduser(f"~/topologies/ssh-hopper/host_keys/host{i+1}")
        subprocess.run([
            "docker", "run", "-d", 
            "--name", name,
            "--hostname", name,
            "--network", "ssh-net",
            "-v", f"{os.path.abspath(vol)}:/etc/ssh/external_keys",
            "-p", f"{port}:22",
            "pqssh-server:latest"
            ], check=True)

        print(f"\n[+] Updating known_hosts for {name} (port {port})")
        subprocess.run([
            "ssh-keygen", "-R", f"[localhost]:{port}"
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        subprocess.run(["sleep", "1"])

        with open(KNOWN_HOSTS, "a") as known_hosts:
            subprocess.run([
                "ssh-keyscan", "-p", str(port), "localhost"
            ], stdout=known_hosts, stderr=subprocess.DEVNULL, check=False)

    #print("\n\n[+] Populating internal known_hosts for inter-host SSH connectivity...")
    #for i in range(count):
    #    name = f"ssh-host{i+1}"
    #    host_keys = subprocess.getoutput(f"ssh-keyscan {name}")
    #    subprocess.run([
    #        "docker", "exec", "-i", name, "bash", "-c",
    #        f"mkdir -p /root/.ssh && echo '{host_keys}' >> /root/.ssh/known_hosts"
    #    ], text=True)


    print("\n[+] All SSH hosts started successfully. Happy hopping!")

def teardown():
    print("[!] Removing PQSSH-Server containers...")
    containers = subprocess.getoutput("docker ps -aq").splitlines()
    if containers:
        subprocess.run(["docker", "rm", "-f"] + containers)
    else:
        print("[i] No containers to tear down.")

    print("[!] Removing ssh-net network...")
    subprocess.run(["docker", "network", "rm", "ssh-net"])

    #print("[!] Cleaning project directory...")
    #subprocess.run(["rm", "-rf", "host_keys"])

    print("[✓] Teardown complete.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Post-Quantum SSH Host Orchestrator")
    parser.add_argument("-n", type=int, default=1, help="Number of SSH hosts to start")
    parser.add_argument("--teardown", action="store_true", help="Tear down all running host servers")
    args = parser.parse_args()

    if args.teardown:
        teardown()
    else:
        build_image()
        start_hosts(args.n)
