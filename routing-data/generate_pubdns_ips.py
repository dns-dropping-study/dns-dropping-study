import os
import sys
import json
import csv
import ipaddress
import re


GOOGLE_RANGE_DATA = os.path.join(os.path.dirname(__file__), "googledns_ip_list.txt")
#GOOGLE_RANGE_DATA = "googledns_ip_list.txt"

GOOGLE_RANGE = []


pub_resolver_asn_list = {
    "1.1.1.1": [395747, 13335],
    "208.67.222.222": [36692],
    "209.244.0.3": [3356],
    "156.154.70.1": [12008],
    "64.6.64.6": [12008],
    "77.88.8.8": [13238, 208398]
}


def read_google_data():
    global GOOGLE_RANGE
    with open(GOOGLE_RANGE_DATA, 'r') as file:
        ranges = []
        for line in file:
            parts = line.split(",")
            ip_range = parts[0]
            try:
                GOOGLE_RANGE.append(ipaddress.IPv4Network(ip_range))
            except ValueError:
                GOOGLE_RANGE.append(ipaddress.IPv6Network(ip_range))


def check_google_ip(ip_list):
    read_google_data()
    return check_google_ip_aux(ip_list)


def check_google_ip_aux(ip_list):
    google_list = set([])
    others = set([])
    for ip in ip_list:
        ip_addr = ipaddress.ip_address(ip)
        if any(ip_addr in ip_range for ip_range in GOOGLE_RANGE):
            google_list.add(ip)
        else:
            others.add(ip)
    return list(google_list), list(others)



