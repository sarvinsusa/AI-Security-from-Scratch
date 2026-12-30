"""Apply an expiring exception only to its exact scope and live evidence."""
from dataclasses import dataclass


@dataclass(frozen=True)
class ExceptionRecord:
    scope: str
    requirement: str
    owner: str
    approver: str
    expires: int
    control: str


def exception_status(record, scope, requirement, now, waivable, verified_controls):
    if type(now) is not int or now < 0 or type(record.expires) is not int or record.expires <= 0:
        raise ValueError("invalid policy clock")
    if not all(isinstance(value, str) and value.strip() for value in (
            record.owner, record.approver, record.scope, record.requirement, record.control)):
        raise ValueError("incomplete exception record")
    if (scope, requirement) != (record.scope, record.requirement):
        return "scope mismatch"
    if requirement not in waivable:
        return "requirement cannot be waived"
    if record.owner == record.approver:
        return "independent approval required"
    if now >= record.expires:
        return "exception expired"
    if (scope, requirement, record.control) not in verified_controls:
        return "compensating control not verified"
    return "exception active"


if __name__ == "__main__":
    record = ExceptionRecord("pilot", "automated-review", "product", "risk", 10, "manual-review")
    args = {"waivable": {"automated-review"}, "verified_controls": {("pilot", "automated-review", "manual-review")}}
    print("tick 9:", exception_status(record, "pilot", "automated-review", 9, **args))
    print("tick 10:", exception_status(record, "pilot", "automated-review", 10, **args))
