import random
import time
from urllib.parse import urlencode

from .base import BaseOntologyPortalSearcher

import requests


class FIBOSearcher(BaseOntologyPortalSearcher):

    TERMS_DELAY_REQUEST = 5

    def search_fibo_term(self, term, n_results=5):
        """
        Search for a term in the FIBO API and return top results.

        Args:
            term (str): The search term
            n_results (int): Number of results to return

        Returns:
            list: List of dictionaries with label, @id, and description
        """
        # First request: search for the term
        search_url = "https://spec.edmcouncil.org/fibo/ontology/api/find"
        search_params = {
            'term': term,
            'mode': 'advance',
            'useHighlighting': 'false',
            'findProperties': 'rdfs_label.purl_description.skos_definition'
        }

        search_params = {
            'term': term,
            'mode': 'advance',
            'useHighlighting': 'false',
            'findProperties': 'rdfs_label.purl_description.skos_definition'
        }
        query_string = urlencode(search_params).replace('+', '%20')
        url = f"{search_url}?{query_string}"

        try:
            # Search for the term
            search_response = requests.get(url)
            search_response.raise_for_status()
            search_data = search_response.json()

            results = []
            search_results = search_data.get('results', [])[:n_results]

            # For each result, get detailed information
            for result in search_results:
                iri = result.get('iri')
                label = result.get('label')

                if iri:


                    # Extract description from detailed response
                    description = self._get_fibo_description(iri)

                    result_dict = {
                        'label': label,
                        '@id': iri,
                        'description': description
                    }
                    results.append(result_dict)

            return results

        except requests.exceptions.RequestException as e:
            print(f"Error making FIBO request: {e}")
            return []
        except (KeyError, IndexError, TypeError) as e:
            print(f"Error processing FIBO response: {e}")
            return []

    def _get_fibo_description(self, iri):
        """
        Extract description from FIBO entity data.

        Args:
            iri (str): The IRI to get detailed description for

        Returns:
            str: The description text or None if not found
        """
        sleep_time = random.uniform(0.5, 2)
        time.sleep(sleep_time)
        entity_url = "https://spec.edmcouncil.org/fibo/ontology/api/entity"
        entity_response = requests.get(entity_url, params={'iri': iri})
        entity_response.raise_for_status()
        entity_data = entity_response.json()
        description = None

        try:
            result = entity_data.get('result', {})
            properties = result.get('properties', {})

            # Get description directly from Glossary.definition
            if 'Glossary' in properties:
                glossary = properties['Glossary']
                if 'definition' in glossary:
                    definitions = glossary['definition']
                    if definitions and isinstance(definitions, list) and len(definitions) > 0:
                        definition_obj = definitions[0]
                        if isinstance(definition_obj, dict) and 'value' in definition_obj:
                            description = definition_obj['value']

        except (KeyError, TypeError, IndexError) as e:
            print(f"Error extracting FIBO description: {e}")

        return description

    def search(self, term):
        """
        Search for a term in FIBO ontology.

        Args:
            term (str): The search term

        Returns:
            list: List of dictionaries with label, @id, and description
        """
        return self.search_fibo_term(term, n_results=5)
