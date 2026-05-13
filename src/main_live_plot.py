import matplotlib.pyplot as plt

from config import MEASUREMENT_JSON_FILES
from mqtt_client import create_mqtt_client, connect_mqtt
from logging_io import save_message_json
from plotter import create_live_rssi_figure, update_live_rssi_plot

def main():
    client = create_mqtt_client()
    connect_mqtt(client)

    client.loop_start()

    fig, axes = create_live_rssi_figure()

    plt.ion()
    fig.show()

    try:
        while True:
            update_live_rssi_plot(fig, axes)
            fig.canvas.draw()
            fig.canvas.flush_events()
            plt.pause(0.5)

    except KeyboardInterrupt:
        print("Interrupted by keyboard")

    finally:
        client.loop_stop()
        client.disconnect()
        save_message_json(MEASUREMENT_JSON_FILES[0]) # identify the file to store
        print("Job finished")


if __name__ == "__main__":
    main()