
from core.timeutils import format_minutes_since_8am


class HashTable:
    def __init__(self, capacity=97):

        self._capacity = capacity
        self._buckets = [[] for _ in range(capacity)]
        self._size = 0

    def _hash(self, key: int) -> int:

        return key % self._capacity

    def insert(self, package_id: int, address: str, deadline: str, city: str,
               zip_code: str, weight: str, status: str = "At Hub", delivery_time=None):
        """
        For rubric A:
        I need package ID as input and inserts all components into the table.
        """
        idx = self._hash(package_id)
        bucket = self._buckets[idx]


        from core.package import Package
        pkg = Package(package_id, address, deadline, city, zip_code, weight, status, delivery_time)


        for i in range(len(bucket)):
            k, _ = bucket[i]
            if k == package_id:
                bucket[i] = (package_id, pkg)
                return
        bucket.append((package_id, pkg))
        self._size += 1

    def get(self, package_id: int):
        """
        Here I need rubric B (lookup) in next step, but I need kept here for cohesion.
        Returns the Package or None if not found.
        """
        idx = self._hash(package_id)
        bucket = self._buckets[idx]
        for k, v in bucket:
            if k == package_id:
                return v
        return None

    def __len__(self):
        return self._size



    def lookup(self, package_id: int):
        """
        For Rubric B:
        I need Performs a lookup by package ID and returns the following components:
        (address, deadline, city, zip_code, weight, status, delivery_time_str)
        """
        pkg = self.get(package_id)
        if pkg is None:
            return None
        return (
            pkg.address,
            pkg.deadline,
            pkg.city,
            pkg.zip_code,
            pkg.weight,
            pkg.status,
            format_minutes_since_8am(pkg.delivery_time)
        )