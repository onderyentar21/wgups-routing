class Package:
    __slots__ = (
        "package_id",
        "address",
        "original_address",
        "deadline",
        "city",
        "zip_code",
        "weight",
        "status",
        "delivery_time"
    )

    def __init__(self, package_id, address, deadline, city, zip_code, weight,
                 status="At Hub", delivery_time=None):
        self.package_id = int(package_id)
        self.address = address
        self.original_address = address
        self.deadline = deadline
        self.city = city
        self.zip_code = zip_code
        self.weight = weight
        self.status = status
        self.delivery_time = delivery_time