
import os
import ssl

import uvicorn


TLS_CERT_FILE = os.getenv(
    "TLS_CERT_FILE",
    "/run/tls/gateway.crt"
)

TLS_KEY_FILE = os.getenv(
    "TLS_KEY_FILE",
    "/run/tls/gateway.key"
)


def tls_context_factory(config, default_ssl_context_factory):
    """Create a TLS context that requires TLS 1.3."""

    context = default_ssl_context_factory()

    context.minimum_version = ssl.TLSVersion.TLSv1_3
    context.maximum_version = ssl.TLSVersion.TLSv1_3

    return context


if __name__ == "__main__":

    uvicorn.run(
        "gateway.main:app",
        host="0.0.0.0",
        port=8000,
        ssl_certfile=TLS_CERT_FILE,
        ssl_keyfile=TLS_KEY_FILE,
        ssl_context_factory=tls_context_factory
    )
