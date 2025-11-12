# Student ID: 012206098

from pathlib import Path
from core.hash_table import HashTable
from core.loaders import load_packages, load_distance_matrix
from ui.cli import run_cli

def project_root() -> Path:

    return Path(__file__).resolve().parent

def data_path(filename: str) -> str:
    return str(project_root() / "data" / filename)

def main():

    ht = HashTable()
    load_packages(data_path("packages.csv"), ht)
    print(f"[OK] Packages loaded into HashTable. Count = {len(ht)}")


    locations, dist_matrix = load_distance_matrix(data_path("distances.csv"))
    print(f"[DBG] First 5 locations: {locations[:5]}")
    print(f"[OK] Distance matrix loaded. Locations = {len(locations)}")


    sample_id = 1
    comp = ht.lookup(sample_id)
    if comp:
        addr, deadline, city, zip_code, weight, status, dtime = comp
        print(f"[Lookup] #{sample_id} -> {addr}, {city} {zip_code}, dl={deadline}, w={weight}, status={status}, delivered_at={dtime}")


    run_cli(ht, locations, dist_matrix)

if __name__ == "__main__":
   main()