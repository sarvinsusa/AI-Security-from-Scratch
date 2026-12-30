"""Deduplicate active alert signals and escalate unacknowledged incidents."""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Incident:
    owner: str
    deadline: int
    count: int = 1
    acknowledged: bool = False


class Router:
    def __init__(self, routes, fallback, sla):
        if not fallback or type(sla) is not int or sla <= 0 or any(not owner for owner in routes.values()):
            raise ValueError("require owners, a fallback, and a positive SLA")
        self.routes = dict(routes)
        self.fallback = fallback
        self.sla = sla
        self._active = {}
        self._last_tick = 0

    def _advance(self, now):
        if type(now) is not int or now < self._last_tick:
            raise ValueError("clock must not move backward")
        self._last_tick = now

    def record(self, service, rule, now):
        if not service or not rule:
            raise ValueError("require service and rule")
        self._advance(now)
        key = (service, rule)
        if key in self._active:
            incident = self._active[key]
            self._active[key] = replace(incident, count=incident.count + 1)
        else:
            self._active[key] = Incident(self.routes.get(service, self.fallback), now + self.sla)
        return self._active[key]

    def acknowledge(self, key, actor):
        incident = self._active[key]
        if actor != incident.owner:
            raise PermissionError("only the assigned owner can acknowledge")
        self._active[key] = replace(incident, acknowledged=True)

    def overdue(self, now):
        self._advance(now)
        return sorted((key, self.fallback) for key, incident in self._active.items()
                      if not incident.acknowledged and now >= incident.deadline)


if __name__ == "__main__":
    router = Router({"gateway": "platform"}, "security-oncall", 5)
    router.record("gateway", "spike", 10)
    incident = router.record("gateway", "spike", 13)
    print(f"owner: {incident.owner}; duplicate count: {incident.count}; deadline: {incident.deadline}")
    print("escalations:", router.overdue(15))
