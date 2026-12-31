---
sidebar_position: 2
---
# Docker

**Docker** packages an application with everything it needs, so it runs the same on every machine.

| Word | Meaning |
| :--- | :--- |
| **Image** | A read-only template: your code plus its environment |
| **Container** | A running instance of an image |
| **Dockerfile** | The recipe for an image |
| **Registry** | Where images are shared (Docker Hub) |
| **Volume** | Storage that survives the container |

A container is not a virtual machine: it shares the host's kernel, so it starts quickly.

## Commands

```bash
docker build -t chai-api .                       # build an image
docker run --env-file .env -p 127.0.0.1:8000:8000 chai-api # host port : container port
docker ps                                        # running containers
docker logs -f <container>
docker exec -it <container> sh                   # look inside
docker stop <container>
```

Without `127.0.0.1:`, the port is open on **every** network interface. Do that only when others should reach it.

## Dockerfile

```dockerfile
FROM node:24-alpine
WORKDIR /app

# copied first: this layer is reused until the package files change
COPY package*.json ./
RUN npm ci --omit=dev

COPY --chown=node:node . .
USER node
EXPOSE 8000
CMD ["node", "src/index.js"]
```

`.dockerignore`:

```
node_modules
.env*
.git
```

> [!CAUTION]
> Don't `COPY` secrets or set them with `ENV` in a Dockerfile: anyone with the image can read them.

## Compose: several containers

```yaml
# compose.yaml
services:
  api:
    build: .
    ports: ["127.0.0.1:8000:8000"] # this machine only
    environment:
      MONGODB_URI: mongodb://db:27017 # "db" is the service name below
    depends_on: [db]
  db:
    image: mongo:8
    volumes: [mongo-data:/data/db]

volumes:
  mongo-data:
```

```bash
docker compose up --build
docker compose down      # add -v to also delete the data
```

- Containers reach each other by **service name**, not `localhost`.
- `depends_on` sets the start order; it does not wait until the database is ready, so your app should retry.
