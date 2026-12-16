"""TCP-мост между опубликованным портом контейнера и loopback-сервером.

Сам server.py намеренно слушает только 127.0.0.1. Мост принимает соединения
на 0.0.0.0:8080 и передаёт байты без изменений на 127.0.0.1:PORTAL_PORT,
поэтому заголовки Host и Origin, которые проверяет сервер, сохраняются.
"""
import os
import select
import socket
import socketserver

LISTEN = ("0.0.0.0", int(os.environ.get("PORTAL_PROXY_PORT", "8080")))
UPSTREAM = ("127.0.0.1", int(os.environ.get("PORTAL_PORT", "8775")))


class Handler(socketserver.BaseRequestHandler):
    def handle(self):
        try:
            upstream = socket.create_connection(UPSTREAM, timeout=10)
        except OSError:
            return
        self.request.settimeout(None)
        upstream.settimeout(None)
        try:
            while True:
                readable, _, _ = select.select([self.request, upstream], [], [], 60)
                if not readable:
                    break
                for source in readable:
                    data = source.recv(65536)
                    if not data:
                        return
                    target = upstream if source is self.request else self.request
                    target.sendall(data)
        except OSError:
            pass
        finally:
            upstream.close()


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    with Server(LISTEN, Handler) as server:
        server.serve_forever()
