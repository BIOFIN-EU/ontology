#!/usr/bin/env python3

import random
import os
import json
import time

import pandas as pd

from existing_terms import AgroPortalSearcher, FIBOSearcher

TERMS_DELAY_REQUEST = 5

portals ={
    'agroportal': AgroPortalSearcher(),
    'fibo': FIBOSearcher(),
}


def retrieve_from_ontologies(term, existing_result=None):
    results = {}
    for portal_name, portal_api in portals.items():
        if existing_result and portal_name in existing_result:
            print(f"Using existing results for portal: {portal_name}")
            results[portal_name] = existing_result[portal_name]
            continue

        portal_res = portal_api.search(term)
        results[portal_name] = portal_res
    return results

def load_existing_results(output_file):
    if os.path.exists(output_file):
        with open(output_file, 'r') as file:
            return json.load(file)
    return {}

def save_results(output_file, results_dict):
    with open(output_file, 'w') as file:
        json.dump(results_dict, file, indent=4)
    return results_dict


def process_keywords_file(input_file='keywords.txt', output_file='keywords_results.json'):
    # Load existing results
    keywords_results = load_existing_results(output_file)
    with open(input_file, 'r') as file:
        all_keywords = [line.strip() for line in file if line.strip()]

    # Filter out keywords that already have results

    for keyword in all_keywords:
        print(f"\n{'='*50}")
        print(f"Searching for: '{keyword}'")
        print(f"{'='*50}")

        results = retrieve_from_ontologies(keyword, existing_result=keywords_results.get(keyword, {}))

        if not results:
            print("No results found or error occurred.")
            continue

        for portal, portal_results in results.items():
            print(f"\nResults from {portal.capitalize()}:")
            if not portal_results:
                print("  No results found.")
                continue
            for i, result in enumerate(portal_results, 1):
                print(f"Result {i}:")
                print(f"  Label: {result['label']}")
                print(f"  ID: {result['@id']}")
                print(f"  Description: {result['description']}")
                print()
        keywords_results[keyword] = results

        save_results(output_file, keywords_results)
        sleep_time = random.uniform(TERMS_DELAY_REQUEST - 2, TERMS_DELAY_REQUEST + 2)
        print(f"Sleeping for {sleep_time:.2f} seconds to respect rate limits...")
        time.sleep(sleep_time)

    return keywords_results


# Example usage
if __name__ == "__main__":
    process_keywords_file()
