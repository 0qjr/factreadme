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
