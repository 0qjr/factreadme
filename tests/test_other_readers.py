import pytest

from factreadme.readers.docker import read_docker_commands
from factreadme.readers.environment import read_variable_names
from factreadme.readers.fivem import parse_fields, read_fivem_manifest
from factreadme.readers.license import find_license_file, identify_license


def test_fivem_comments_and_computed_values_are_ignored():
    fields = parse_fields(
        """
        -- name 'commented'
        --[[ name 'long
        comment' ]]
        name ('Real -- name')
        description 'Version ' .. version
        author [[Some
        one]]
        dependencies { 'first', "sec\\"ond", key = 'keyed', prefix .. 'computed', { 'nested' } }
        if IsDuplicityVersion() then
            name 'conditional'
        end
        """
    )

    assert fields["name"] == ["Real -- name"]
    assert fields["description"] == []
    assert fields["author"] == ["Some\n        one"]
    assert fields["dependencies"] == ["first", 'sec"ond']


def test_unfinished_fivem_manifest_does_not_block(create_project):
    manifest = read_fivem_manifest(create_project({"fxmanifest.lua": "name 'Shop'\nfiles { 'a'"}))

    assert manifest.name == "Shop"


def test_docker_ports_come_from_the_final_stage(create_project):
    source = "FROM a AS b\nEXPOSE 1\nFROM c\nexpose 80/tcp 53/udp $PORT\n"
    commands = read_docker_commands(create_project({"Dockerfile": source}), "@Me/My App")

    assert commands == [
        "docker build -t me-my-app .",
        "docker run -p 80:80 -p 53:53/udp me-my-app",
    ]


def test_only_variable_names_are_read(create_project):
    example = "# NOTE=no\nAPI_KEY=visible-value\nexport PORT = 80\nAPI_KEY=again\nnot a variable\n"
    folder = create_project({".env.example": example, ".env": "PRIVATE=secret"})

    assert read_variable_names(folder) == ["API_KEY", "PORT"]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Apache License\nVersion 2.0, January 2004", "Apache-2.0"),
        ("GNU GENERAL PUBLIC LICENSE\n  Version 3, 29 June 2007", "GPL-3.0"),
        ("GNU AFFERO GENERAL PUBLIC LICENSE\nVersion 3, 19 November 2007", "AGPL-3.0"),
        ("GNU LESSER GENERAL PUBLIC LICENSE\nVersion 3, 29 June 2007", "LGPL-3.0"),
        ("Mozilla Public License Version 2.0", "MPL-2.0"),
        ("All rights reserved.", None),
    ],
)
def test_license_is_identified(create_project, text, expected):
    path = find_license_file(create_project({"License.txt": text}))

    assert identify_license(path) == expected
