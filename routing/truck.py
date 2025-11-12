


class Truck:
    __slots__ = (
        "name", "speed_mph", "capacity",
        "miles_traveled", "time_min",
        "location_idx", "loaded_ids", "route_log",
        "start_time_min"
    )

    def __init__(self, name, speed_mph=18.0, capacity=16, start_time_min=0, start_loc_idx=0):
        self.name = name
        self.speed_mph = float(speed_mph)
        self.capacity = int(capacity)
        self.miles_traveled = 0.0
        self.time_min = int(start_time_min)
        self.location_idx = int(start_loc_idx)
        self.loaded_ids = []
        self.route_log = []
        self.start_time_min = int(start_time_min)

    def can_load_more(self):
        return len(self.loaded_ids) < self.capacity

    def drive(self, to_idx, distance_miles):

        minutes = int(round((distance_miles / self.speed_mph) * 60))
        self.time_min += minutes
        self.miles_traveled += float(distance_miles)
        self.route_log.append((self.time_min, self.location_idx, to_idx, float(distance_miles)))
        self.location_idx = to_idx