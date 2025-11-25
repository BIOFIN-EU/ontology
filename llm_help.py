import re
import os
import json

import requests


def run_llm_on_keyword(term, terms_dict):
    existing_terms = {}
    context = f"""
    Context: This is from an ontology about Biodiversity and Finance.
    Term: {term}
    Options from ontologies:
    """
    for ontology_name, concepts in terms_dict.items():
        context += f"\nFrom {ontology_name}:\n"
        for concept in concepts:
            label = concept.get('label', '')
            desc = concept.get('description', '')
            concept_id = concept.get('@id', '')
            context += f"- {label} (@id: {concept_id})"
            existing_terms[concept_id] = concept
            if desc:
                context += f": {desc}"
            context += "\n"

    prompt = f"{context}\nWhich is the best equivalent class for '{term}'? Return ONLY the @id string, nothing else. And if none is suitable, return 'NONE' and nothing else."
    response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "mistral:7b-instruct",
                "prompt": prompt,
                "stream": False
            }
        )
    result = response.json()
    match_id = result.get('response', '').strip().replace('"', '')
    print(f"{term}: {result['response']}")
    correct_term = existing_terms.get(match_id)
    if correct_term:
        return correct_term

    url_match = re.search(r'https?://[^\s]+', match_id)

    if url_match:
        match_id = url_match.group(0)
        correct_term = existing_terms.get(match_id)
        if correct_term:
            return correct_term
    return {
        '@id': match_id,
        'error': 'ERROR MATCHING to ORIGINAL TERMS',
        'llm_response': result.get('response', ''),
    }





def load_existing_results(output_file):
    if os.path.exists(output_file):
        with open(output_file, 'r') as file:
            return json.load(file)
    return {}

def save_results(output_file, results_dict):
    with open(output_file, 'w') as file:
        json.dump(results_dict, file, indent=4)
    return results_dict

def process_keywords_file(input_file='keywords_results.json', output_file='keywords_results_improved.json'):
    # Load existing results
    keywords_results = load_existing_results(input_file)
    existing_keywords_results = load_existing_results(output_file)
    if not existing_keywords_results:
        existing_keywords_results = keywords_results.copy()


    for term, term_dict in keywords_results.items():
        print(f"\n{'='*50}")
        print(f"Recommendation for: '{term}'")
        print(f"{'='*50}")
        if existing_keywords_results.get(term, {}).get('llm_suggestion'):
            print(f"Skipping '{term}' as it already has LLM suggestion.")
            continue
        llm_results = run_llm_on_keyword(term, term_dict)

        existing_keywords_results[term]['llm_suggestion'] = llm_results

        save_results(output_file, existing_keywords_results)

    return existing_keywords_results


# Example usage
if __name__ == "__main__":
    process_keywords_file()
