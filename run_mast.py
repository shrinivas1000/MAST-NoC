import subprocess
import re
import sys

def run_simulation(injection_rate, sim_cycles=10000):
    mc_nodes = "0,3,12,15"
    
    cmd = [
        "./build/NULL/gem5.opt",
        "configs/example/garnet_synth_traffic.py",
        "--network=garnet",
        "--num-cpus=16",
        "--num-dirs=16",
        "--topology=Mesh_XY",
        "--mesh-rows=4",
        f"--sim-cycles={sim_cycles}",
        "--synthetic=incast",
        f"--injectionrate={injection_rate}",
    ]
    
    print(f"Running injection rate: {injection_rate}...")
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    
    if result.returncode != 0:
        print(f"Simulation failed at rate {injection_rate}")
        return None
        
    return extract_latency()

def extract_latency():
    try:
        with open("m5out/stats.txt", "r") as f:
            for line in f:
                if "system.ruby.network.average_packet_latency" in line:
                    match = re.search(r'\s+([0-9.]+)\s+', line)
                    if match:
                        return float(match.group(1))
    except FileNotFoundError:
        pass
    return None

def main():
    rates = [0.02, 0.04, 0.06, 0.08, 0.10, 0.12, 0.15]
    results = {}
    
    for rate in rates:
        latency = run_simulation(rate)
        if latency:
            results[rate] = latency
            print(f"Rate: {rate:.2f} | Latency: {latency} ticks")
        else:
            print(f"Rate: {rate:.2f} | Network Deadlocked")
            break

if __name__ == "__main__":
    main()