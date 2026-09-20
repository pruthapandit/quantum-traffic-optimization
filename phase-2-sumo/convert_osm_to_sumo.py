import os
import sys
import subprocess

def convert_osm():
    output_dir = 'phase-2-sumo'
    osm_file = os.path.join(output_dir, "sanjose.osm")
    net_file = os.path.join(output_dir, "sanjose.net.xml")
    route_file = os.path.join(output_dir, "sanjose.rou.xml")
    cfg_file = os.path.join(output_dir, "sanjose.sumocfg")

    if not os.path.exists(osm_file):
        sys.exit(f"Missing {osm_file}: Please download map.osm from openstreetmap.org and save it to phase-2-sumo/sanjose.osm first!")

    # Convert OSM map to SUMO Network File using netconvert
    print("Converting OpenStreetMap geometry to SUMO network...")
    netcmd = [
        "netconvert",
        "--osm-files", osm_file,
        "--o", net_file, 
        "--geometry.remove", "true",
        "--ramps.guess", "true",
        "--junctions.join", "true",
        "--tls.guess", "true",
        "--tls.discard-simple", "true"
    ]
    subprocess.run(netcmd, check=True)

    # Generate Realistic Peak-Hour Vehicle Demands matching exact map edges
    sumo_home = os.environ.get("SUMO_HOME")
    if not sumo_home:
        sys.exit("SUMO_HOME environment variable not set.")

    random_trips_script = os.path.join(sumo_home, "tools", "randomTrips.py")

    print("Calibrating vehicle demand routes for peak traffic...")
    trip_cmd = [
        sys.executable, random_trips_script,
        "-n", net_file,
        "-r", route_file,
        "-e", "1000",
        "-p", "1.5",            # High Flow: 1 vehicle every 1.5 seconds
        "--fringe-factor", "5", # Prioritize vehicles entering/existing main arterial edges
        "--validate"
    ]
    subprocess.run(trip_cmd, check=True)

    # Build Configuration File
    print("Building Real-World SUMO Configuration File...")
    with open(cfg_file, "w") as f:
        f.write(f'''<configuration>
    <input>
        <net-file value="sanjose.net.xml"/>
        <route-files value="sanjose.rou.xml"/>
    </input>
    <time>
        <begin value="0"/>
        <end value="1000"/>
    </time>
</configuration>''')

    print(f"Real-World San Jose Network successfully compiled in '{output_dir}/'")

if __name__ == '__main__':
    convert_osm()