# Multi-stage build: download vtracer binary in a separate stage so the final
# image stays slim and doesn't need a Rust toolchain.

FROM alpine:3.20 AS vtracer-fetch
ARG VTRACER_VERSION=0.6.4
ARG TARGETARCH
RUN apk add --no-cache curl tar
RUN set -eux; \
    case "$TARGETARCH" in \
        amd64) TRIPLE="x86_64-unknown-linux-musl" ;; \
        arm64) TRIPLE="aarch64-unknown-linux-musl" ;; \
        *) echo "unsupported arch: $TARGETARCH" >&2; exit 1 ;; \
    esac; \
    cd /tmp && \
    curl -fL -o vtracer.tar.gz "https://github.com/visioncortex/vtracer/releases/download/${VTRACER_VERSION}/vtracer-${TRIPLE}.tar.gz" && \
    tar -xzf vtracer.tar.gz && \
    install -m 0755 vtracer /usr/local/bin/vtracer

FROM node:22-alpine AS runner
ENV NODE_ENV=production

# bun for the package manager, imagemagick for the icon pipeline,
# tini to forward signals to the Node process so docker stop is graceful.
RUN apk add --no-cache imagemagick imagemagick-jpeg librsvg tini python3 py3-pip bash coreutils && \
    npm install --global bun@1.3.5 @anthropic-ai/claude-code

COPY --from=vtracer-fetch /usr/local/bin/vtracer /usr/local/bin/vtracer

WORKDIR /app
COPY package.json bunfig.toml ./
RUN bun install

COPY tsconfig.json ./
COPY src ./src
COPY briefs ./briefs
COPY guidelines ./guidelines
COPY assets ./assets

EXPOSE 3001
ENTRYPOINT ["/sbin/tini", "--"]
CMD ["bun", "run", "start"]
