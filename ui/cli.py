# ui/cli.py
from routing.engine import simulate_day, _fmt_time, PKG9_FIXED_MIN, PKG9_WRONG_ADDR, PKG9_CORRECT_ADDR, DELAYED_PKGS, \
    DELAYED_ARRIVAL_MIN
import datetime
import re


def _parse_time(text: str) -> int | None:
    s = text.strip().lower().replace(".", ":")
    s = re.sub(r"\s+", " ", s)

    try:
        t = datetime.datetime.strptime(s.upper(), "%I:%M %p")
        return max(0, (t.hour - 8) * 60 + t.minute)
    except ValueError:
        pass

    m = re.fullmatch(r"(\d{1,2}):(\d{2})", s)
    if m:
        hh = int(m.group(1))
        mm = int(m.group(2))
        if 0 <= hh <= 23 and 0 <= mm <= 59:
            if hh >= 12:
                hh12 = 12 if hh == 12 else hh - 12
                return max(0, ((hh12 + 12) - 8) * 60 + mm)
            return max(0, (hh - 8) * 60 + mm)
    return None


def _status_line(hash_table, pid: int, query_min: int) -> str:

    pkg = hash_table.get(pid)
    if not pkg:
        return f"#{pid:02d} | <missing>"


    if pid == 9:
        addr = PKG9_WRONG_ADDR if query_min < PKG9_FIXED_MIN else PKG9_CORRECT_ADDR
    else:
        addr = pkg.address

    deadline = pkg.deadline
    city = pkg.city
    zip_code = pkg.zip_code
    weight = pkg.weight
    delivered_time = pkg.delivery_time


    if pid in DELAYED_PKGS and query_min < DELAYED_ARRIVAL_MIN:
        status = "DELAYED"
        when = "-"
    elif delivered_time is not None and delivered_time <= query_min:
        status = "Delivered"
        when = _fmt_time(delivered_time)
    elif delivered_time is not None and query_min > 0:
        status = "En Route"
        when = "-"
    else:
        status = "At Hub"
        when = "-"

    return f"#{pid:02d} | {status:9s} | {when:8s} | {addr}, {city} {zip_code} | by {deadline} | {weight}kg"


def _snapshot_for_truck(hash_table, pkg_ids, query_min, truck_name):
    print(f"\n--- {truck_name} @ {_fmt_time(query_min)} ---")
    for pid in pkg_ids:
        print(_status_line(hash_table, pid, query_min))


def _print_truck_overview(trucks, assignments, hash_table):
    print("\nWestern Governors University Parcel Service Program\n")
    total = 0.0
    for t in trucks:
        depart = _fmt_time(t.start_time_min)
        ret = _fmt_time(t.time_min)
        miles = t.miles_traveled
        total += miles
        print(f"{t.name} departed hub at: {depart}")
        print(f"{t.name} returned to hub at: {ret}")
        print(f"{t.name} traveled {miles:.1f} miles")
    print(f"Total distance traveled for all trucks: {total:.1f} miles\n")

    for name in ("Truck 1", "Truck 2", "Truck 3"):
        ids = assignments[name]
        print(f"Package IDs on {name}:\n{ids}\n")


def run_cli(hash_table, locations, dist_matrix):
    trucks, deliveries, total_miles, assignments = simulate_day(hash_table, locations, dist_matrix)

    _print_truck_overview(trucks, assignments, hash_table)

    print("type an option to:")
    print("[1] get SINGLE package STATUS details at a specific time")
    print("[2] get ALL package FULL details at a specific time")
    print("[0] quit program")

    while True:
        choice = input("[?]: ").strip()
        if choice == "0":
            break

        elif choice == "1":
            pid_str = input("Enter package ID (1-40): ").strip()
            time_str = input("Enter time (e.g., 9:45 AM): ").strip()
            try:
                pid = int(pid_str)
                qmin = _parse_time(time_str)
                if pid < 1 or pid > 40 or qmin is None:
                    raise ValueError
            except ValueError:
                print("⚠️ Invalid input. Example: ID=23, Time=10:15 AM")
                continue
            print(f"\n--- Package #{pid:02d} @ {_fmt_time(qmin)} ---")
            print(_status_line(hash_table, pid, qmin))
            print()

        elif choice == "2":
            time_str = input("Enter time (e.g., 12:30 PM): ").strip()
            qmin = _parse_time(time_str)
            if qmin is None:
                print("⚠️ Invalid time. Example: 9:45 AM")
                continue
            for name in ("Truck 1", "Truck 2", "Truck 3"):
                _snapshot_for_truck(hash_table, assignments[name], qmin, name)
            print()

        else:
            print("Please select 1, 2 or 0.")