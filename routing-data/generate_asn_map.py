import json
import os
import sys
import re
import ipaddress
from datetime import datetime

import config
import asn_mapper


OUTPUT_PATH = "../output/resolver_asn_map.json"
PUB_DATA_PATH = "../output/pub_resolver_merged_log.json"
LOC_DATA_PATH = "../output/loc_resolver_merged_log.json"
RIPE_DATA_PATH = "../ripe-atlas/results/"
RIPE_PROBE_PATH = "../ripe-atlas/probe_data/"

visited = set([])
last_available_date = None

def check_last_date():
    path = "caida/"
    files = [fn for fn in os.listdir(path) if fn.startswith("routeviews-rv2")]
    sorted_files = sorted(files, key=lambda x: datetime.strptime(x[15:23], "%Y%m%d"))

    last_date = sorted_files[-1][15:23]
    return last_date


def extract_ips(logs):
    ips = []
    for log in logs:
        if " IN A " in log or " IN TLSA " in log:
            match = re.search(r'client @[^ ]+ ([0-9.]+)#', log)
            if match:
                ips.append(match.group(1))
    return set(ips)


def is_private_ip(ip):
    try:
        ip_obj = ipaddress.ip_address(ip)
        return ip_obj.is_private
    except ValueError:
        return False


def read_ripe_file(target_ips):
    dirs = os.listdir(RIPE_DATA_PATH)
   
    if 'old' in dirs:
        dirs.remove('old')

    for directory in dirs:
        time = directory.split("_")[0]
        if len(time) == 6:
            time = "20" + time

        if not time_checker(time):
            continue

        dir_path = os.path.join(RIPE_DATA_PATH, directory)
        files = os.listdir(dir_path)
        data_files = [fn for fn in files if fn.endswith("results.json")]
        
        resolver_data_file = [fn for fn in files if fn.startswith("ripe_probe_logs_")]
        if len(resolver_data_file) > 0:
            resolver_data_file = resolver_data_file[0]
        else:
            resolver_data_file = None

        for fn in data_files:
            with open(os.path.join(dir_path, fn), "r") as f:
                data = json.load(f)
                for entry in data:
                    if entry['from'] != '':
                        ip = entry['from']
                        if not time in target_ips:
                            target_ips[time] = set([])

                        if not (time, ip) in visited:
                            target_ips[time].add(ip)

                    if 'resultset' in entry:
                        for r_entry in entry['resultset']:
                            if 'dst_addr' in r_entry and r_entry['dst_addr'] != '' and r_entry['dst_addr'] != None:
                                ip = r_entry['dst_addr']
                                if not time in target_ips:
                                    target_ips[time] = set([])
                                if not (time, ip) in visited:
                                    target_ips[time].add(ip)

                            if 'src_addr' in r_entry and r_entry['src_addr'] != '' and r_entry['src_addr'] != None:
                                ip = r_entry['src_addr']
                                if not time in target_ips:
                                    target_ips[time] = set([])
                                if not (time, ip) in visited:
                                    target_ips[time].add(ip)
                    
                    if 'result' in entry:
                        if 'dst_addr' in entry and entry['dst_addr'] != '' and entry['dst_addr'] != None:
                            ip = entry['dst_addr']
                            if not time in target_ips:
                                target_ips[time] = set([])
                            if not (time, ip) in visited:
                                target_ips[time].add(ip)
                        if 'src_addr' in entry and entry['src_addr'] != '' and entry['src_addr'] != None:
                                ip = entry['src_addr']
                                if not time in target_ips:
                                    target_ips[time] = set([])
                                if not (time, ip) in visited:
                                    target_ips[time].add(ip)
 

            if resolver_data_file:
                with open(os.path.join(dir_path, resolver_data_file), "r") as f:
                    data = json.load(f)
                    probes = data.keys()
                    for probe in probes:
                        ips = extract_ips(data[probe])
                        if not time in target_ips:
                            target_ips[time] = set([])

                        for ip in ips:
                            if not (time, ip) in visited:
                                target_ips[time].add(ip)


    probe_dirs = os.listdir(RIPE_PROBE_PATH)
    if 'old' in probe_dirs:
        probe_dirs.remove('old')

    for directory in probe_dirs:
        time = directory.split("_")[0]
        if len(time) == 6:
            time = "20" + time

        if not time_checker(time):
            continue

        dir_path = os.path.join(RIPE_PROBE_PATH, directory)
        files = os.listdir(dir_path)
        data_files = [fn for fn in files if fn.startswith("ripe_probe_info_")]
       
        for fn in data_files:
            with open(os.path.join(dir_path, fn), "r") as f:
                data = json.load(f)
                entry_list = data['results']
                for entry in entry_list:
                    ip = entry['address_v4']
                    if ip != None and ip != '' and ip != "None":
                        if not time in target_ips:
                            target_ips[time] = set([])
                        if not (time, ip) in visited:
                            target_ips[time].add(ip)
    
    return target_ips


def time_checker(date):
    if datetime.strptime(date, "%Y%m%d") > datetime.strptime(last_available_date, "%Y%m%d"):
        return False
    return True


def read_scan_file():
    global last_available_date
    last_available_date = check_last_date()
 
    target_ips = {}

    with open(PUB_DATA_PATH, 'r') as f:
        for line in f:
            raw = json.loads(line.strip())

            time = raw.get('date')
            if not time_checker(time):
                continue

            if not time in target_ips:
                target_ips[time] = set([])

            if not (time, raw['ip']) in visited:
                target_ips[time].add(raw['ip'])

            for resolver in config.OPEN_RESOLVERS:
                curr_data = raw.get(resolver)

                for rrtype in config.RR_TYPES:
                    rr_results = curr_data.get(rrtype)
                    for data in rr_results:
                        if 'resolver_ip' in data:
                            ips = data['resolver_ip']
                            for ip in ips:
                                if not (time, ip) in visited:
                                    target_ips[time].add(ip)
 
    with open(LOC_DATA_PATH, 'r') as f:
        for line in f:
            raw = json.loads(line.strip())

            time = raw.get('date')
            if not time_checker(time):
                continue

            if not time in target_ips:
                target_ips[time] = set([])

            if not (time, raw['ip']) in visited:
                target_ips[time].add(raw['ip'])

            resolver_ips = raw.get('target_resolver_ip')
            if len(resolver_ips) > 0:
                for ip in resolver_ips:
                    if not (time, ip) in visited:
                        target_ips[time].add(ip)
                   
                    curr_data = raw.get(ip)
                    for rrtype in config.RR_TYPES:
                        rr_results = curr_data.get(rrtype)
                        for data in rr_results:
                            if 'resolver_ip' in data:
                                ips = data['resolver_ip']
                                for ip in ips:
                                    if not (time, ip) in visited:
                                        target_ips[time].add(ip)
        
    #target_ips = read_ripe_file(target_ips) 
    dates = target_ips.keys()
    for date in dates:
        if len(target_ips[date]) == 0:
            continue

        print(f"Date: {date} / # of IPs to map: {len(target_ips[date])}")
        result = asn_mapper.find_asn(target_ips[date], date)
        write_output(result, date)


def read_output():
    global visited

    with open(OUTPUT_PATH, "r") as f:
        for line in f:
            entry = json.loads(line.strip())
            date = entry[0]
            ip = entry[1]
            visited.add((date, ip))


def write_output(data, date):

    with open(OUTPUT_PATH, "a") as f:
        for ip, record in data.items():
            json_line = [date, ip, record]
            f.write(json.dumps(json_line) + "\n")
            f.flush()


def gen_asn_map():
    read_output()
    read_scan_file()


if __name__ == "__main__":    
    gen_asn_map()
