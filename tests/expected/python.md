# weather-cli

Shows the weather of a city in the terminal

Languages: Python.

## Installation

Required: `Python >=3.12`.

```
git clone https://github.com/example/weather-cli
cd weather-cli
pip install .
```

## Usage

Commands available after installation:

* `weather`

## Configuration

Environment variables listed in `.env.example`:

* `WEATHER_API_KEY`
* `WEATHER_UNIT`

## Dependencies

* `httpx`
* `rich`

## Structure

```
├── src/
│   └── weather/
├── tests/
│   └── check_weather.py
├── .env.example
├── .gitignore
├── LICENSE
├── pyproject.toml
└── setup.py
```

## License

[MIT](LICENSE)
