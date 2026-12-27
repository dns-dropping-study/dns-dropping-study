import pandas as pd
import json
import ipaddress
from collections import defaultdict
from datetime import datetime
import glob
import os


directory = "routing-data/caida/"


def load_ip_asn_mapping_old(file_path):
    ip_asn_df = pd.read_csv(file_path, sep=r"\s+", header=None, names=["prefix", "prefix_length", "asn"])
    network_dict = defaultdict(list)

    for _, row in ip_asn_df.iterrows():
        network = ipaddress.ip_network(f"{row['prefix']}/{row['prefix_length']}")
        
        asns = row['asn']
        if "_" in asns:
            asns = row['asn'].split('_')
        elif "," in asns:
            asns = row['asn'].split(',')
        else:
            asns = [asns]

        for asn in asns:
            network_dict[asn].append(network)
    return network_dict


def load_ip_asn_mapping(file_path):
    ip_asn_df = pd.read_csv(file_path, sep=r"\s+", header=None, names=["prefix", "prefix_length", "asn"])
    network_dict = defaultdict(list)

    for _, row in ip_asn_df.iterrows():
        network = ipaddress.ip_network(f"{row['prefix']}/{row['prefix_length']}")
        
        asns = row['asn']
        if "_" in asns:
            asn = row['asn'].split('_')[0]
        elif "," in asns:
            asn = row['asn'].split(',')[0]
        else:
            asn = asns

        network_dict[asn].append(network)
    return network_dict


def load_asn_org_mapping():
    asn_to_org = {}
    org_info = {}

    asn_org_file_list = [fn for fn in os.listdir(directory) if fn.endswith("as-org2info.jsonl")]
    asn_org_file_list = sorted(asn_org_file_list, key=lambda x: datetime.strptime(x[:8], "%Y%m%d"))

    for file_path in asn_org_file_list:
        with open(os.path.join(directory, file_path), "r") as f:
            for line in f:
                entry = json.loads(line.strip())
                if entry["type"] == "ASN":
                    if entry["organizationId"].startswith("@"):
                        continue
                    asn_to_org[entry["asn"]] = entry["organizationId"]
                elif entry["type"] == "Organization":
                    org_id = entry["organizationId"]
                    if org_id in org_info:
                        if entry.get("name"):
                            org_info[org_id]["name"] = entry["name"]
                            org_info[org_id]["country"] = entry["country"]
                    else:
                        org_info[org_id] = {
                            "name": entry.get("name", None),
                            "country": entry.get("country", None)
                        }

    return asn_to_org, org_info


def map_ip_list_to_org(ip_list, network_dict, asn_to_org, org_info):
    mapped_data = {}

    for ip in ip_list:
        ip_addr = ipaddress.ip_address(ip)
        matched_asn = None 
        max_prefix_length = -1

        for asn, networks in network_dict.items():
            for network in networks:
                if ip_addr in network:
                    if network.prefixlen > max_prefix_length:
                        max_prefix_length = network.prefixlen
                        matched_asn = asn
                    #elif network.prefixlen == max_prefix_length:
                    #    matched_asns.add(asn)

        if matched_asn:
            org_id = asn_to_org.get(matched_asn, None)
            org_details = org_info.get(org_id, {})
            org_name = org_details.get("name", None)
            country = org_details.get("country", None)
            mapped_data[ip] = (matched_asn, org_name, country)
        else:
            mapped_data[ip] = (None, None, None)

        
        #if matched_asns:
        #    ip_mappings = []
        #    for asn in matched_asns:
        #        org_id = asn_to_org.get(asn, None)
        #        org_details = org_info.get(org_id, {})
        #        org_name = org_details.get("name", None)
        #        country = org_details.get("country", None)
        #        ip_mappings.append((asn, org_name, country))
        #    mapped_data[ip] = ip_mappings
        #else:
        #    mapped_data[ip] = [(None, None, None)]

    return mapped_data


def find_ip_asn_file(date, pattern="routeviews-rv2-*-*.pfx2as"):
    files = glob.glob(os.path.join(directory, pattern))

    for file in files:
        if date in file:
            return file
    raise FileNotFoundError(f"No file found for date {date}")
    exit()


def find_asn(ip_list, date):
    ip_asn_file_path = find_ip_asn_file(date)

    ip_asn_df = load_ip_asn_mapping(ip_asn_file_path)
    asn_to_org, org_info = load_asn_org_mapping()

    ip_asn_org_map = map_ip_list_to_org(ip_list, ip_asn_df, asn_to_org, org_info)
    return ip_asn_org_map



if __name__ == "__main__": 
    date = "20250313"
    ip_asn_file_path = find_ip_asn_file(date)
    #ip_asn_file_path = "routeviews-rv2-20241025-1800.pfx2as"

    ip_asn_df = load_ip_asn_mapping(ip_asn_file_path)
    asn_to_org, org_info = load_asn_org_mapping()

    ip_list = ["1.0.0.1", "8.8.8.8", "192.0.2.1"]
    ip_list = ["5.45.234.201"]
    ip_asn_org_map = map_ip_list_to_org(ip_list, ip_asn_df, asn_to_org, org_info)
   
    print(ip_asn_org_map)



