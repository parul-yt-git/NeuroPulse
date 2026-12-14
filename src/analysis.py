
import numpy as np


def analyse_simulation(results):
    """
    Calculate important measurements from
    a Hodgkin-Huxley simulation.
    """

    time = results["time"]
    voltage = results["voltage"]

    peak_index = np.argmax(voltage)

    peak_voltage = voltage[peak_index]
    peak_time = time[peak_index]

    resting_voltage = voltage[0]

    minimum_voltage = np.min(voltage)

    # Detect action potentials using a
    # 0 mV peak criterion.
    spike_indices = np.where(
        (voltage[1:-1] > voltage[:-2]) &
        (voltage[1:-1] > voltage[2:]) &
        (voltage[1:-1] > 0)
    )[0] + 1

    spike_times = time[spike_indices]

    return {
        "resting_voltage": float(resting_voltage),
        "peak_voltage": float(peak_voltage),
        "peak_time": float(peak_time),
        "minimum_voltage": float(minimum_voltage),
        "spike_count": int(len(spike_indices)),
        "spike_times": spike_times
    }
