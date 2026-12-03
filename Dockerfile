FROM debian:bookworm-slim AS builder

ARG GODOT_VERSION=4.7.2-stable
ARG GODOT_TEMPLATE_DIR=4.7.2.stable

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    libfontconfig1 \
    unzip \
    && rm -rf /var/lib/apt/lists/*

RUN ARCH="$(uname -m)" \
    && case "$ARCH" in \
        x86_64|amd64) GODOT_ARCH="x86_64" ;; \
        aarch64|arm64) GODOT_ARCH="arm64" ;; \
        *) echo "Unsupported architecture: $ARCH" >&2; exit 1 ;; \
    esac \
    && curl -fsSL --retry 3 --retry-delay 2 "https://github.com/godotengine/godot/releases/download/${GODOT_VERSION}/Godot_v${GODOT_VERSION}_linux.${GODOT_ARCH}.zip" -o /tmp/godot.zip \
    && unzip -q /tmp/godot.zip -d /tmp/godot \
    && mv "/tmp/godot/Godot_v${GODOT_VERSION}_linux.${GODOT_ARCH}" /usr/local/bin/godot \
    && chmod +x /usr/local/bin/godot \
    && godot --version \
    && rm -rf /tmp/godot /tmp/godot.zip

RUN curl -fsSL --retry 3 --retry-delay 2 "https://github.com/godotengine/godot/releases/download/${GODOT_VERSION}/Godot_v${GODOT_VERSION}_export_templates.tpz" -o /tmp/templates.tpz \
    && mkdir -p "/root/.local/share/godot/export_templates/${GODOT_TEMPLATE_DIR}" \
    && unzip -q -j /tmp/templates.tpz "templates/version.txt" "templates/web_*" -d "/root/.local/share/godot/export_templates/${GODOT_TEMPLATE_DIR}" \
    && rm -f /tmp/templates.tpz

WORKDIR /project
COPY corrida-caldo-de-cana/ /project/

RUN rm -rf /project/.godot \
    && godot --headless --path /project --import \
    && mkdir -p /out \
    && godot --headless --path /project --export-release "Web" /out/index.html \
    && test -f /out/index.html \
    && test -f /out/index.js \
    && test -f /out/index.wasm \
    && test -f /out/index.pck

FROM nginx:alpine

COPY nginx.conf /etc/nginx/nginx.conf
COPY --from=builder /out /usr/share/nginx/html

RUN nginx -t

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
