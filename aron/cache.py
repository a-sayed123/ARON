import time

class CacheManager:
    def __init__(self):
        self.cache = {}
        self.expire = 0
        
    def get(self, url):
        if url not in self.cache:
            print("[CACHE] MISS")
            return None
        expired = self.cache[url].get("expire")
        if expired and time.time() > expired:
            del self.cache[url]
            print("[CACHE] EXPIRED")
            return None
        print("[CACHE] HIT")
        return self.cache[url]["body"]
      
    def put(self, cache_object):
        cache_control = cache_object.get("cache_control")
        url = cache_object.get("url") 
        body = cache_object.get("body")
        default_ttl = cache_object.get("ttl")
        ttl_seconds = None
        if not cache_control: return
        if "max-age" in cache_control:
            for directive in map(str.strip, cache_control.split(",")):
                if directive.startswith("max-age="):
                    try:
                        ttl_seconds = int(directive.removeprefix("max-age="))
                    except ValueError:
                        ttl_seconds = default_ttl
                    break
        else:
            ttl_seconds = default_ttl
        
        if ttl_seconds is None or ttl_seconds <= 0:
            return
        
        self.cache[url] = {
            "body": body,
            "expire": time.time() + ttl_seconds,
        }
        print("[CACHE] STORED")