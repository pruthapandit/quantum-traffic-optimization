import os
import sys
import subprocess

def generate_sumo_grid():
    output_dir = "phase-2-sumo"
    net_file = os.path.join(output_dir, "grid4x4.net.xml")
    route_file = os.path.join(output_dir, "grid4x4.rou.xml")
    cfg_file = os.path.join(output_dir, "grid4x4.sumocfg")

    # Generate 4x4 Grid Network using SUMO netgenerate
    print("Generating 4x4 SUMO Network file...")
    netcmd = [
        "netgenerate",
        "--grid",
        "--grid.number", "4",
        "--grid.length", "200",
        "--default.lanenumber", "2",
        "--tls.guess", "true",
        "--output-file", net_file
    ]
    subprocess.run(netcmd, check=True)

    # Locate SUMO's built-in randomTrips.py script
    sumo_home = os.environ.get("SUMO_HOME")
    if not sumo_home:
        sys.exit("SUMO_HOME environment variable not set.")
    
    random_trips_script = os.path.join(sumo_home, "tools", "randomTrips.py")

    # Generate Valid Random Routes matching exact network edges
    print("Generating Valid Vehicle Demands via randomTrips.py...")
    trip_cmd = [
        sys.executable, random_trips_script,
        "-n", net_file,
        "-r", route_file,      # Output generated routes directly
        "-e", "1000",          # End simulation time at 1000s
        "-p", "2",             # Period: Spawn a vehicle every 2 seconds
        "--validate"           # Automatically validate generated routes
    ]
    subprocess.run(trip_cmd, check=True)

    # Create Master SUMO Configuration file (.sumocfg)
    print("Creating SUMO Configuration File...")
    with open(cfg_file, "w") as f:
        f.write(f'''<configuration>
    <input>
        <net-file value="grid4x4.net.xml"/>
        <route-files value="grid4x4.rou.xml"/>
    </input>
    <time>
        <begin value="0"/>
        <end value="1000"/>
    </time>
</configuration>''')

        print(f"SUMO XML Files Successfully Created in '{output_dir}/'")

if __name__ == '__main__':
    generate_sumo_grid()
