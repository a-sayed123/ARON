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
      
    def put(self, url, body, response):
        cache_control = response.get("cache-control")
        if cache_control and "max-age" in cache_control:
            _, age = response["cache-control"].split("=")
            age = int(age)
            self.cache[url] = {
                "body": body,
                "expire": time.time() + age,
            }
            print("[CACHE] STORED and age")

        else :
            self.cache[url] = {
                "body": body,
            }
            print("[CACHE] STORED")
