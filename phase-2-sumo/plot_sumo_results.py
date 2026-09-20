import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def generate_sumo_plots():
    csv_path = "phase-2-sumo/simulation_results.csv"

    if not os.path.exists(csv_path):
        print(f"Missing '{csv_path}'. Run run_comparative_experiment.py first")
        return

    # Load logged simulation telemetry
    df = pd.read_csv(csv_path)

    # Set plot theme
    sns.set_theme(style="whitegrid")
    plt.rcParams.update({
        'axes.edgecolor': '#cccccc',
        'axes.labelsize': 11,
        'axes.titlesize': 12
    })

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Plot 1: Halting Delay over Time
    sns.lineplot(
        data=df, x='step', y='halting_delay', hue='mode',
        palette={'Fixed-Time': '#e74c3c', 'QIGA': '#2ecc71'},
        linewidth=2.5, ax=axes[0]
    )
    axes[0].set_title("San Jose Network Halting Delay (Lower is Better)", fontweight='bold')
    axes[0].set_xlabel("Simulation Step (Seconds)")
    axes[0].set_ylabel("Total Halting Delay (Seconds)")
    axes[0].legend(title="Control Strategy")

    # Plot 2: Average Vehicle Speed over Time
    sns.lineplot(
        data=df, x='step', y='avg_speed_mps', hue='mode',
        palette={'Fixed-Time': '#e74c3c', 'QIGA': '#2ecc71'},
        linewidth=2.5, ax=axes[1]
    )
    axes[1].set_title("Average Network Vehicle Speed (Higher is Better)", fontweight='bold')
    axes[1].set_xlabel("Simulation Step (Seconds)")
    axes[1].set_ylabel("Average Speed (m/s)")
    axes[1].legend(title="Control Strategy")

    plt.tight_layout()

    output_img = "phase-2-sumo/san_jose_comparative_performance.png"
    plt.savefig(output_img, dpi=300)

    print(f"Chart saved to '{output_img}'")

if __name__ == '__main__':
    generate_sumo_plots()