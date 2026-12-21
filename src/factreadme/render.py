from collections.abc import Callable
from functools import partial

from factreadme.markdown import escape_text, format_block, format_cell, format_code
from factreadme.project import Project
from factreadme.translation import translate

Translator = Callable[..., str]


def render_readme(project: Project, language: str) -> str:
    text = partial(translate, language)
    sections = [
        (None, render_introduction(project, text)),
        ("installation", render_installation(project, text)),
        ("usage", render_usage(project, text)),
        ("configuration", render_configuration(project, text)),
        ("dependencies", render_list(project.dependencies)),
        ("structure", format_block(project.tree) if project.tree else ""),
        ("license", render_license(project)),
    ]
    blocks = [f"# {escape_text(project.name)}"]
    for title, content in sections:
        if content:
            blocks.extend([f"## {text(f'title_{title}')}"] if title else [])
            blocks.append(content)
    return "\n\n".join(blocks) + "\n"


def join_blocks(*blocks: str) -> str:
    return "\n\n".join(filter(None, blocks))


def render_introduction(project: Project, text: Translator) -> str:
    description = (
        escape_text(project.description) if project.description else text("no_description")
    )
    languages = (
        text("languages", languages=", ".join(project.languages)) if project.languages else ""
    )
    return join_blocks(description, languages)


def render_installation(project: Project, text: Translator) -> str:
    requirements = ", ".join(map(format_code, project.requirements))
    return join_blocks(
        text("requirements", requirements=requirements) if requirements else "",
        render_install_commands(project),
        render_resource_steps(project, text),
        render_docker(project, text),
    )


def render_install_commands(project: Project) -> str:
    if not project.install_commands:
        return ""
    download = []
    if project.repository:
        download = [
            f"git clone {project.repository}",
            f"cd {project.repository.rsplit('/', 1)[-1]}",
        ]
    return format_block([*download, *project.install_commands])


def render_resource_steps(project: Project, text: Translator) -> str:
    if project.resource_folder is None:
        return ""
    return join_blocks(
        text("resource_steps", folder=format_code(project.resource_folder)),
        format_block([f"ensure {project.resource_folder}"]),
    )


def render_docker(project: Project, text: Translator) -> str:
    if not project.docker_commands:
        return ""
    return join_blocks(text("docker"), format_block(project.docker_commands))


def render_usage(project: Project, text: Translator) -> str:
    commands = join_blocks(text("commands"), render_list(project.commands))
    header = f"| {text('column_command')} | {text('column_definition')} |\n| --- | --- |"
    rows = [
        f"| {format_cell(script.invocation)} | {format_cell(script.definition)} |"
        for script in project.scripts
    ]
    return join_blocks(
        commands if project.commands else "",
        "\n".join([header, *rows]) if rows else "",
    )


def render_configuration(project: Project, text: Translator) -> str:
    if not project.variables:
        return ""
    return join_blocks(text("variables"), render_list(project.variables))


def render_list(items: list[str]) -> str:
    return "\n".join(f"* {format_code(item)}" for item in items)


def render_license(project: Project) -> str:
    label = escape_text(project.license or project.license_file or "")
    return f"[{label}]({project.license_file})" if project.license_file else label
