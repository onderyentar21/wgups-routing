# routing/engine.py
from routing.truck import Truck
from core.loaders import build_location_indexer

PKG9_ID = 9
PKG9_FIXED_MIN = (10 - 8) * 60 + 20
PKG9_WRONG_ADDR = "300 State St"
PKG9_CORRECT_ADDR = "410 S State St"


DELAYED_PKGS = {6, 25, 28, 32}
DELAYED_ARRIVAL_MIN = 1 * 60 + 5


def _find_hub_index(locations):
    low = [s.lower() for s in locations]
    for i, s in enumerate(low):
        if "western governors university" in s:
            return i
        if s.strip() in ("hub",):
            return i
    return 1 if len(locations) > 1 else 0


def _distance(dist_matrix, i, j):
    return float(dist_matrix[i][j])


def _minutes_for_miles(miles, mph=18.0):
    return int(round((miles / mph) * 60))


def _deadline_priority(deadline_str):
    if not deadline_str or deadline_str.strip().upper() == "EOD":
        return 999

    parts = deadline_str.strip().split(":")
    if len(parts) >= 2:
        h = int(parts[0])
        m = int(parts[1])
        return h * 60 + m - 8 * 60
    return 999


def _nearest_candidate(curr_idx, candidates, idx_for, dist_matrix, now_min):

    best = None
    best_score = 1e9
    for pkg in candidates:

        if pkg.package_id == PKG9_ID:
            addr = PKG9_CORRECT_ADDR if now_min >= PKG9_FIXED_MIN else PKG9_WRONG_ADDR
        else:
            addr = pkg.address

        loc_idx = idx_for(addr)
        miles = _distance(dist_matrix, curr_idx, loc_idx)


        deadline_min = _deadline_priority(pkg.deadline)
        urgency_penalty = 0.0
        if deadline_min < 999:
            time_left = deadline_min - now_min
            if time_left < 30:
                urgency_penalty = -10.0
            elif time_left < 90:
                urgency_penalty = -3.0


        nine_pen = 0.0
        if pkg.package_id == PKG9_ID and now_min < PKG9_FIXED_MIN:
            nine_pen = 1000.0

        score = miles + urgency_penalty + nine_pen
        if score < best_score:
            best_score = score
            best = (pkg, loc_idx, miles)
    return best


def _deliver_run(truck, pkg_list, idx_for, dist_matrix, start_min, hub_idx):

    truck.start_time_min = start_min
    truck.time_min = start_min

    total_miles = 0.0
    pending = pkg_list[:]
    curr_idx = truck.location_idx

    while pending:
        pick = _nearest_candidate(curr_idx, pending, idx_for, dist_matrix, truck.time_min)
        if pick is None:
            break
        pkg, to_idx, miles = pick


        if pkg.package_id == PKG9_ID and truck.time_min < PKG9_FIXED_MIN:
            others = [p for p in pending if p.package_id != PKG9_ID]
            if others:

                pending.remove(pkg)
                pending.append(pkg)
                continue
            else:

                wait = PKG9_FIXED_MIN - truck.time_min
                truck.time_min += wait

                addr = PKG9_CORRECT_ADDR
                to_idx = idx_for(addr)
                miles = _distance(dist_matrix, curr_idx, to_idx)

        truck.drive(to_idx, miles)
        total_miles += miles

        pkg.status = "Delivered"
        pkg.delivery_time = truck.time_min

        curr_idx = to_idx
        pending.remove(pkg)


    if curr_idx != hub_idx:
        back = _distance(dist_matrix, curr_idx, hub_idx)
        truck.drive(hub_idx, back)
        total_miles += back
        truck.location_idx = hub_idx

    return total_miles


def simulate_day(hash_table, locations, dist_matrix):
    idx_for = build_location_indexer(locations)
    hub_idx = _find_hub_index(locations)


    all_pkgs = []
    for pid in range(1, 41):
        pkg = hash_table.get(pid)
        if pkg:
            all_pkgs.append(pkg)


    truck1_ids = [1, 13, 14, 15, 16, 19, 20, 29, 30, 31, 34, 37, 40]


    truck2_ids = [3, 12, 17, 18, 21, 22, 23, 24, 26, 33, 35, 36, 38, 39]


    truck3_ids = [2, 4, 5, 6, 7, 8, 9, 10, 11, 25, 27, 28, 32]

    truck1_pkgs = []
    truck2_pkgs = []
    truck3_pkgs = []


    for pkg in all_pkgs:
        if pkg.package_id in truck1_ids:
            truck1_pkgs.append(pkg)
        elif pkg.package_id in truck2_ids:
            truck2_pkgs.append(pkg)
        elif pkg.package_id in truck3_ids:
            truck3_pkgs.append(pkg)




    t1 = Truck("Truck 1", start_time_min=0, start_loc_idx=hub_idx)
    t2 = Truck("Truck 2", start_time_min=0, start_loc_idx=hub_idx)
    t3 = Truck("Truck 3", start_time_min=0, start_loc_idx=hub_idx)

    t1.loaded_ids = sorted(truck1_ids)
    t2.loaded_ids = sorted(truck2_ids)
    t3.loaded_ids = sorted(truck3_ids)
    trucks = [t1, t2, t3]


    miles1 = _deliver_run(t1, truck1_pkgs, idx_for, dist_matrix, start_min=0, hub_idx=hub_idx)
    miles2 = _deliver_run(t2, truck2_pkgs, idx_for, dist_matrix, start_min=0, hub_idx=hub_idx)


    start3 = max(DELAYED_ARRIVAL_MIN, min(t1.time_min, t2.time_min))
    miles3 = _deliver_run(t3, truck3_pkgs, idx_for, dist_matrix, start_min=start3, hub_idx=hub_idx)

    total_miles = miles1 + miles2 + miles3

    deliveries = {}
    for pid in range(1, 41):
        pkg = hash_table.get(pid)
        if pkg:
            deliveries[pid] = (pkg.status, pkg.delivery_time)

    assignments = {
        "Truck 1": t1.loaded_ids,
        "Truck 2": t2.loaded_ids,
        "Truck 3": t3.loaded_ids,
    }

    return trucks, deliveries, total_miles, assignments

def pretty_delivery_line(pkg_id, comp):
    addr, deadline, city, zip_code, weight, status, dtime = comp
    if dtime is None or dtime == "":
        when = "-"
    elif isinstance(dtime, str):
        when = dtime
    else:
        when = _fmt_time(dtime)
    return f"#{pkg_id:02d} | {status:9s} | {when:8s} | {addr}, {city} {zip_code} | by {deadline} | {weight}kg"


def _fmt_time(mins_since_8):
    if mins_since_8 is None:
        return "-"
    base = 8 * 60 + mins_since_8
    h24 = (base // 60) % 24
    m = base % 60
    ampm = "AM" if h24 < 12 else "PM"
    h12 = h24 % 12
    if h12 == 0:
        h12 = 12
    return f"{h12}:{m:02d} {ampm}"