from dataclasses import dataclass, field


@dataclass(frozen=True)
class Script:
    invocation: str
    definition: str


@dataclass(frozen=True)
class Manifest:
    name: str | None = None
    description: str | None = None
    license: str | None = None
    repository: str | None = None
    requirement: str | None = None
    dependencies: list[str] = field(default_factory=list)
    install_commands: list[str] = field(default_factory=list)
    scripts: list[Script] = field(default_factory=list)
    commands: list[str] = field(default_factory=list)
