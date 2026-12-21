FROM node:22 AS build
EXPOSE 9999
FROM node:22-slim
EXPOSE 3000 $EXTRA_PORT 5353/udp
CMD ["node", "src/server.ts"]
