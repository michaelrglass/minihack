
# Build the base image
```bash
echo "$GHCR_PAT" | docker login ghcr.io \
  -u michaelrglass \
  --password-stdin

docker build -f docker/Dockerfile -t ghcr.io/michaelrglass/minihack:1.0 .

docker push ghcr.io/michaelrglass/minihack:1.0
```
