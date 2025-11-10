import subprocess
import sys
import argparse



def gen_hostlist():
    try:
        cmd = [
                "docker", "ps", "--filter", "name=ssh-host", "--format", "{{.Names}}"
        ]

        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(result)
        containers = result.stdout.split("\n")
        print(containers[:-1])
        if not containers or containers == ['']:
            return []
        
        num = 0
        for name in reversed(containers[:-1]):
            print(f"[{num+1}] **{name}**")
            print("-------------------")
            print(f"    - External Access: root@localhost:{2222 + num}")
            print(f"    - Internal Name: ssh-host{num + 1}")
            num += 1

        fres = list(reversed(containers))
        return fres
    except Exception as e:
        print(f"\n!!! An error occurred: {e}")
        sys.exit(1)


def main():
    print("----- SSH Hopping Client -----")

    print("\n[i] Listing available hosts...")
    hostlist = gen_hostlist()
    numhosts = len(hostlist)
    print(f"hostlist: {hostlist}")

    print("\n[!] Fetching hop sequence from user...") 
    hop_seq = []
    p = True
    while p == True:
        try:
            seq = input("\nEnter the jump order as a comma-separated list of numbers (e.g., 1,2,3).\nThe last host is the final destination. (Type 'quit' to exit): ").strip()
            if seq.lower() == 'quit':
                sys.exit(1)

            hop_seq = [int(n.strip()) for n in seq.split(',')]
            
            if len(hop_seq) < 1:
                print("Error: Please enter at least one host number.")
                continue

            p = False
            for num in hop_seq:
                if num < 1 or num > numhosts:
                    print(f"Error: Host number {num} is invalid. Please try again.")
                    p = True
                    continue

        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            sys.exit(1)



    print("\n[!] Constructing SSH command...")
    target_host = hostlist[hop_seq[-1]]
    print(f"Target host: {target_host}")
    target_arg = target_port = ""
    ssh_cmd = ["ssh"]
    jump_targets = []
    jump_arg = ""

    if len(hop_seq) == 1:
        # direct single connection
        target_arg = "root@localhost"
        target_port = f"{hop_seq[0] + 2221}"
    else:
        # oh yeah we hoppin now
        jump_hosts = [hostlist[i] for i in hop_seq[:-1]]

        first_jump = jump_hosts[0]
        jump_targets.append(f"root@localhost:{int(first_jump[-1]) + 2221}")

        if len(jump_hosts) > 1:
            for host in jump_hosts[1:]:
                jump_targets.append(f"root@{host}")

        target_arg = f"root@{target_host}"
        target_port = "22"

        jump_arg = ",".join(jump_targets)
        if jump_arg:
            ssh_cmd.extend(["-J", jump_arg])

    ssh_cmd.extend([target_arg, "-p", target_port])

    verbosity = input("Verbose output? [y/n] ").strip()
    if verbosity == 'y':
        ssh_cmd.append("-vvv")

    print("\n----- Executing Command -----")
    print(f"Command: {' '.join(ssh_cmd)}")
    print("-------------------------------\n")

    try: 
        subprocess.run(ssh_cmd)
    except Exception as e:
        print(f"\n!!! An error occurred: {e}")




    #print("\n[!] Constructing SSH command...")
    #target_host = hostlist[hop_seq[-1]]
    
    #jump_targets = []
    #jump_hosts = [hostlist[i] for i in hop_seq[:-1]]

    #if len(jump_hosts) > 1:
    #    jump_targets.append(f"root@{jump_hosts[0]['external_addr']}")
    #    for host in jump_hosts[1:]:
    #        jump_targets.append(f"root@{host['internal_addr']}")


    #jump_arg = ",".join(jump_targets)
    #target_arg = ""
    #target_port = ""
    #if len(jump_hosts) > 1:
    #    target_arg = f"root@{target_host['name']}"
    #    target_port = "22"
    #else:
    #    target_arg = f"root@localhost"
    #    target_port = f"{target_host['local_port']}"

    #ssh_cmd = ["ssh"]
    #if jump_arg:
    #   ssh_cmd.extend(["-J", jump_arg])

    #ssh_cmd.extend([target_arg, "-p", target_port])

    #verbosity = input("Verbose output? [y/n] ").strip()
    #if verbosity == 'y':
    #    ssh_cmd.append("-vvv")

    #print("\n----- Executing Command -----")
    #print(f"Command: {' '.join(ssh_cmd)}")
    #print("-------------------------------\n")

    #try:
    #    subprocess.run(ssh_cmd)
    #except Exception as e:
    #    print(f"\n!!! An error occurred: {e}")


if __name__ == '__main__':
    #parser = argparse.ArgumentParser(description="Post-Quantum SSH Host Orchestrator")
    #parser.add_argument("-n", type=int, default=1, help="Number of SSH hosts in the network")
    #args = parser.parse_args()

    main()    

