ROLE_PERMISSIONS: dict[str, set[str]] = {
    "clinician": {
        "patients:read",
        "patients:update",
        "medications:read",
        "medications:reconcile",
        "appointments:read",
        "discharges:read",
        "discharges:update",
        "discharges:approve",
    },
    "care_coordinator": {
        "patients:read",
        "medications:read_limited",
        "appointments:read",
        "appointments:manage",
        "discharges:read",
        "discharges:update",
    },
    "pharmacist": {
        "patients:read_limited",
        "medications:read",
        "medications:reconcile",
        "appointments:read_limited",
        "discharges:read_limited",
    },
    "admin": {
        "users:manage",
        "roles:manage",
        "audit:read",
    },
}