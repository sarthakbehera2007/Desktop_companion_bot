import psutil
import json


def collect_processes():
    processes = []

    for process in psutil.process_iter(
        ["pid", "name", "exe", "username", "cmdline"]
    ):
        try:
            info = process.info

            processes.append({
                "pid": info["pid"],
                "name": info["name"],
                "exe": info["exe"],
                "username": info["username"],
                "cmdline": info["cmdline"]
            })

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    return processes


if __name__ == "__main__":
    data = collect_processes()

    print(json.dumps(data, indent=2))