import socket, ssl

class SocketManager:
    def __init__(self):
        # Socket cache dictionary
        self.cache = {}
        
    def getSocket(self, scheme, host, port):
        key = (host, port)
        if key in self.cache:
            return self.cache[key]
        
        s = socket.socket(
                family=socket.AF_INET,
                type=socket.SOCK_STREAM,
                proto=socket.IPPROTO_TCP,
            )
        s.connect((host, port))
        if scheme == "https":
            ctx = ssl.create_default_context()
            s = ctx.wrap_socket(s, server_hostname=host)
        self.cache[key] = s
        return s

    def close_all(self):
        for s in self.cache.values():
            s.close()
        self.cache.clear()
