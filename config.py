RR_TYPES = ["A", "DNSKEY", "TLSA", "HTTPS"]

OPEN_RESOLVERS = ["8.8.8.8", # Google
                  "1.1.1.1",  # Cloudflare
                  "208.67.222.222", # OpenDNS
                  "209.244.0.3", # Level3
                  "156.154.70.1", # Vercara (Neustar)
                  "64.6.64.6", # Vercara (Verisign)
                  "77.88.8.8",] # Yandex


OPEN_RESOLVERS_DOH = {"Google": "https://dns.google/dns-query", # Google
                      "Cloudflare": "https://cloudflare-dns.com/dns-query"} # Cloudflare


OPEN_RESOLVERS_NAME = {"8.8.8.8": "Google",
                       "1.1.1.1": "Cloudflare",
                       "208.67.222.222": "OpenDNS",
                       "9.9.9.9": "Quad9",
                       "209.244.0.3": "Level3",
                       "156.154.70.1": "Neustar",
                       "64.6.64.6": "Verisign",
                       "45.90.28.0": "NextDNS",
                       "77.88.8.8": "Yandex"}


OPEN_RESOLVER_ORG_MAP = {"8.8.8.8": ["google llc"],
                       "1.1.1.1": ["cloudflare"],
                       "208.67.222.222": ["cisco opendns"],
                       "9.9.9.9": ["woodynet", "i3d.net "],
                       "209.244.0.3": ["level 3"],
                       "156.154.70.1": ["vercara"],
                       "64.6.64.6": ["vercara"],
                       "77.88.8.8": ["yandex"]}
