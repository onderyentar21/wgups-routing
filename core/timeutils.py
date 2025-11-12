def format_minutes_since_8am(mins):

    if mins is None:
        return None
    total_minutes = 8 * 60 + mins
    h24 = (total_minutes // 60) % 24
    m = total_minutes % 60
    ampm = "AM" if h24 < 12 else "PM"
    h12 = h24 % 12
    if h12 == 0:
        h12 = 12
    return f"{h12}:{m:02d} {ampm}"

def parse_time_input(s):
    h, m = map(int, s.split(":"))
    return h * 60 + m