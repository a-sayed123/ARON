import socket, gzip
from .helpers.soket_manager import SocketManager
from .cache import CacheManager
import sys

pool = SocketManager()
cache = CacheManager()

class URL:
    def __init__(self, url):
        self.schemes = ["https", "http", "file", "data"]
        
        if url.startswith("view-source:"):
            self.is_view_source = True
            url = url[len("view-source:"):]
        else:
            self.is_view_source = False

        self.scheme, url = url.split(":", 1)
        self.status_code = 0
        self.redirect_count = 0
        
        if self.scheme != "data":
            url = url[2:]
            
        assert self.scheme in self.schemes
        
        self.request_headers = {
            "Host": "",
            "Connection": "keep-alive",
            "User-Agent": "GeneralSkinetBrowser/1.0",
            "Accept-Encoding": "gzip",
        }

        if self.scheme == "file":
            # file : ///E:/FrontEnd/Contents/browser/test.html
            self.path = url[3:] if url.startswith("/") else url
            return
        elif self.scheme == "data":
            # data:text/html,Hello General Ahmed!
            self.media_type, self.body = url.split(",", 1)
            return
        
        if self.scheme == "http": # not encrypted
            self.port = 80
        elif self.scheme == "https": # encrypted
            self.port = 443

        if "/" not in url:
            url = url + "/"

        self.request_headers["Host"], url = url.split("/", 1)
        self.path = "/" + url

        if ":" in self.request_headers["Host"]:
            self.request_headers["Host"], port = self.request_headers["Host"].split(":",1)
            self.port = int(port)

        self.response_headers = {}

    def request(self, raw=False, default_cache_ttl=0):
        cache_key = (self.scheme, self.request_headers["Host"], self.port, self.path) 
        cachedData = cache.get(cache_key)
        
        if cachedData :
            return cachedData
        
        if self.scheme == "file":
            return self.readFile(self.path)

        elif self.scheme == "data":
            return self.body
        

        s =  pool.getSocket(self.scheme, self.request_headers["Host"], self.port)
        
        request = f"GET {self.path} HTTP/1.1\r\n"        
        for key, value in self.request_headers.items():
            request += f"{key}: {value}\r\n"
        request += "\r\n"
        try:
            s.send(request.encode("utf8"))
        except (socket.error, BrokenPipeError):
            del pool.cache[(self.response_headers["Host"], self.port)]
            s = pool.getSocket(self.scheme, self.response_headers["Host"], self.port)
            s.settimeout(3.0)
            s.send(request.encode("utf8"))

        response = s.makefile("rb")
        statusline = response.readline().decode("utf-8")
        version, status, explanation = statusline.split(" ", 2)
        self.status_code = int(status)
        
        while True:
            line_bytes = response.readline()
            if line_bytes in (b"\r\n", b"\n", b""):
                break
            line = line_bytes.decode("utf-8")
            if ":" in line:
                header, value = line.split(":", 1)
                self.response_headers[header.casefold()] = value.strip()

        content = ""

        if "content-length" in self.response_headers:
            # extract the response length
            length = int(self.response_headers["content-length"])
            # read the byites is only sended
            body_bytes = response.read(length)
            if self.isWrapped():
                body_bytes = gzip.decompress(body_bytes)
        elif self.response_headers.get("transfer-encoding") == "chunked":
            body_bytes = bytearray()
            while True:
                chunk_len_str = response.readline().strip()
                if not chunk_len_str:
                    break
                chunk_len = int(chunk_len_str, 16)
                if chunk_len == 0:
                    response.readline()
                    break
                body_bytes.extend(response.read(chunk_len))
                response.readline()
            if self.isWrapped():
                body_bytes = gzip.decompress(body_bytes)
        else:
            try:
                body_bytes = response.read()
                if self.isWrapped():
                    body_bytes = gzip.decompress(body_bytes)
            except socket.timeout:
                pass
        cache_control = self.response_headers.get("cache-control")
        if not cache_control and not (200 <= self.status_code < 300):
            print("[CACHE] DENIED")
        else:
            if "no-cache" in cache_control or "private" in cache_control:
                print("[CACHE] NOT CACHEABLE")
            elif "no-store" in cache_control:
                print("[CACHE] NO STORE")
            else:
                cache_entry = {
                    "url": cache_key,
                    "body": content,
                    "cache_control": cache_control,
                    "ttl": default_cache_ttl,
                }
                cache.put(cache_entry)
        if raw:
            return body_bytes
        
        return body_bytes.decode("utf-8", errors="replace")
    
    def readFile(self, path):
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                return f.read()
        except FileNotFoundError:
            return f'''<h1><span style="color: red;">404</span> Not Found </h1><p> The local file <b>{path}</b> was not found.</p>'''
        except PermissionError: 
            return f'''<h1>403 Forbidden</h1><p> Permission denied to access <b>{path}</b>.</p>''' 
        except Exception as e:
            return f'''<h1>500 Internal Error</h1><p> Error reading file: {str(e)}</p>'''

    def isWrapped(self):
        return self.response_headers.get("content-encoding") == "gzip"

def show(body, is_view_source=False):
    Entities = {
        "lt": "<",
        "gt": ">",
        "amp": "&",
        "quot": '"',
        "nbsp": " ",
        "#xFDFA": "ﷺ"
    }
    filtered_body = ""
    in_tag = False
    in_entite = False
    for c in body:
        if c == "<" and not is_view_source:
            in_tag = True
        elif c == ">" and not  is_view_source:
            in_tag = False
        elif not in_tag or is_view_source:
            if c == "&":
                in_entite = True 
                entity_buffer = ""
            elif c == ";" and in_entite:
                in_entite = False
                if entity_buffer in Entities:
                    filtered_body += Entities[entity_buffer]
                else:
                    filtered_body += "&" + entity_buffer + ";"
            elif in_entite:
                entity_buffer += c
            else:
                filtered_body += c
    print(filtered_body)
        
def load(url, max_redirect=10):
    redirect_count = 0
    while redirect_count < max_redirect:
        body = url.request()
        
        if 300 <= url.status_code < 400 and "location" in url.response_headers:
            redirect_count += 1
            new_location = url.response_headers["location"]
            # print(f"DEBUG: Redirecting ({redirect_count}) to -> {new_location}")
            
            if new_location.startswith("http://") or new_location.startswith("https://"):
                url = URL(new_location)
            else:
                if not new_location.startswith("/"):
                    new_location = "/" + new_location
                full_url = f"{url.scheme}://{url.request_headers['Host']}{new_location}"
                url = URL(full_url)
        else:
            break
        
        
    if redirect_count >= max_redirect:
        print("Error: Too many redirects (Redirect Loop Detected!)")
        return
    show(body, url.is_view_source)

def save_chapter_to_file(url_str, filename):
    url = URL(url_str)
    # جلب النص وتجريده من الـ HTML (استخدام دالة show أو معالجة النص)
    body = url.request()
    
    # تنظيف النصوص من الـ HTML Tags (نفس المنطق الذي نستخدمه للاستعراض)
    in_tag = False
    text_content = []
    
    for c in body:
        if c == "<":
            in_tag = True
        elif c == ">":
            in_tag = False
        elif not in_tag:
            text_content.append(c)
            
    clean_text = "".join(text_content)
    
    # كتابة النص داخل ملف txt بحفظ UTF-8 يدعم كافة الحروف
    with open(filename, "w", encoding="utf-8") as file:
        file.write(clean_text)
        
    print(f"\n✅ تم حفظ الفصل بنجاح في الملف: '{filename}'")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        dest = URL(sys.argv[1])
        load(dest)
    else:
        url = URL("http://examble.com")
        load(url)
