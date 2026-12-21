# factreadme

[Français](README.fr.md)

factreadme writes a starter README from the files found in a repository, and checks that an existing README still matches the project.

![Terminal showing the differences found by factreadme](docs/check.png)

## Installation

Python 3.11 or later and [pipx](https://pipx.pypa.io) are required.

```
pipx install git+https://github.com/0qjr/factreadme
```

## Usage

### Preview a README

`factreadme [path]` prints the result and writes nothing. For a small FiveM resource, `factreadme garage` gives:

````markdown
# Garage

Player's garage with vehicle storage

Languages: Lua, HTML.

## Installation

Place the `garage` folder in the `resources` folder of the server, then add this line to `server.cfg`:

```
ensure garage
```

## Dependencies

* `/server:7290`
* `oxmysql`
* `ox_lib`

## Structure

```
├── client/
│   └── main.lua
├── html/
│   └── index.html
├── server/
│   └── main.lua
├── config.lua
└── fxmanifest.lua
```
````

### Write it

```
$ factreadme photo-wall --write
README written: photo-wall/README.md

$ factreadme photo-wall --write
photo-wall/README.md already exists. Add --force to replace it.
```

When the description is not found, the README contains a sentence marked "To complete". Any other missing information gives no section.

### Check an existing README

```
$ factreadme photo-wall --check
README.md:29  The script "build" does not exist in package.json.
README.md:41  The file or folder "public/style.css" does not exist.
```

The check covers `README.md` and its translations such as `README.fr.md`. It reports:

* scripts, files and folders that no longer exist;
* a package manager other than the one of the lock file;
* variables cited but unknown, and variables of `.env.example` that are not mentioned;
* commands provided by a Python or Node package that are not mentioned;
* a license that differs from the license file, or is not mentioned.

Exit codes: 0 when nothing is reported, 1 when there are differences, 2 for an error.

## What is read

| File | Information |
| --- | --- |
| `package.json` and its lock file | name, description, scripts, commands, dependencies, Node.js version, package manager |
| `pyproject.toml`, `requirements.txt` | name, description, commands, dependencies, Python version |
| `fxmanifest.lua` | name, description, dependencies |
| `Dockerfile` | exposed ports |
| `LICENSE` | license |
| `.env.example` | variable names, never their values |

Files ignored by git are left out. The code of the project is never executed, `.env` is never read and no network request is made.

## Configuration

There is no configuration file. The language of the messages and of the README follows the system. `--lang en` or `--lang fr` changes it.

## Known limits

* Only the manifests at the root of the folder are read. The packages of a monorepo are not described.
* `setup.py` is not read, because its values can depend on code.
* In `fxmanifest.lua`, values computed by code are ignored.
* The check does not judge free text. It reads commands, paths, links and variables, and skips code blocks marked `markdown`.
* Languages are recognized by file extension.

## License

[MIT](LICENSE)
