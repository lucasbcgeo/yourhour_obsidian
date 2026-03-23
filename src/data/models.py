from dataclasses import dataclass, field


@dataclass
class AppUsage:
    name: str
    duration_seconds: float
    launch_count: int = 0


@dataclass
class DailyUsage:
    date: str
    total_seconds: float
    apps: list[AppUsage] = field(default_factory=list)
