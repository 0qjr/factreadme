# @example/photo-wall

Displays the photos of a folder on a \<wall\>

Languages: TypeScript, JavaScript, CSS.

## Installation

Required: `Node.js >=22`.

```
git clone https://github.com/example/photo-wall
cd photo-wall
pnpm install
```

With Docker:

```
docker build -t example-photo-wall .
docker run -p 3000:3000 -p 5353:5353/udp example-photo-wall
```

## Usage

| Command | Runs |
| --- | --- |
| `pnpm run dev` | `vite` |
| `pnpm run build` | `vite build \| tee build.log` |
| `pnpm run test:unit` | `node --test` |

## Dependencies

* `express`
* `sharp`

## Structure

```
├── public/
│   └── style.css
├── src/
│   ├── clean.js
│   └── server.ts
├── Dockerfile
├── package.json
└── pnpm-lock.yaml
```

## License

Apache-2.0
