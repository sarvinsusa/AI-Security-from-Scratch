"""Review canonical destinations and final address records without network I/O."""

from ipaddress import ip_address, ip_network

EGRESS = {"models.example": ip_network("192.0.2.0/28")}


def review(host: str, port: int, addresses: tuple[str, ...]) -> str:
    network = EGRESS.get(host)
    if network is None or port != 443:
        return "destination-denied"
    if not addresses:
        return "unresolved"
    try:
        candidates = tuple(ip_address(address) for address in addresses)
    except ValueError:
        return "invalid-address"
    if any(address not in network for address in candidates):
        return "address-denied"
    return "allowed"


if __name__ == "__main__":
    for host, addresses in (
        ("models.example", ("192.0.2.5",)),
        ("telemetry.example", ("192.0.2.5",)),
        ("models.example", ("192.0.2.5", "198.51.100.7")),
    ):
        print(f"{host} {', '.join(addresses)}: {review(host, 443, addresses)}")
