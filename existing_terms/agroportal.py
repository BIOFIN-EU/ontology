from urllib.parse import urlencode

from .base import BaseOntologyPortalSearcher

import requests

class AgroPortalSearcher(BaseOntologyPortalSearcher):

    AGROPORTAL_API_KEY = '1de0a270-29c5-4dda-b043-7c3580628cd5'

    def _get_agroportal_label(self, item):
        # Get preferred label
        pref_label = item.get('prefLabel', {})

        label = None
        if pref_label:
            # Try to get English label first
            if 'en' in pref_label and pref_label['en']:
                label = pref_label['en'][0]
            else:
                # If no English, get the first available language
                available_languages = list(pref_label.values())
                if available_languages and available_languages[0]:
                    label = available_languages[0][0]
        return label


    def _get_agroportal_description(self, item):
        # Get definition/description
        definition = item.get('definition', {})

        description = None
        if definition:
            # Handle case where definition might be a list instead of dict
            if isinstance(definition, list):
                if definition:
                    description = definition[0]
            elif isinstance(definition, dict):
                # Try to get English definition first
                if 'en' in definition and definition['en']:
                    description = definition['en'][0]
                else:
                    # If no English, get the first available language
                    available_definitions = list(definition.values())
                    if available_definitions and available_definitions[0]:
                        description = available_definitions[0][0]

        return description

    def merge_results_lists(self, list1, list2):

        seen_ids = set()
        merged_results = []

        # Add all items from first list
        for item in list1:
            item_id = item.get('@id')
            if item_id and item_id not in seen_ids:
                seen_ids.add(item_id)
                merged_results.append(item)

        # Add items from second list that aren't already present
        for item in list2:
            item_id = item.get('@id')
            if item_id and item_id not in seen_ids:
                seen_ids.add(item_id)
                merged_results.append(item)

        return merged_results


    def search_agroportal_term(self, term, n_results=5, require_definition=False):
        """
        Search for a term in the AgroPortal API and return top 5 results.

        Args:
            term (str): The search term

        Returns:
            list: List of dictionaries with label, @id, and description
        """
        url = "https://data.agroportal.lirmm.fr/search"
        params = {
            'q': term,
            'lang': 'all',
            'also_search_properties': 'true',
            'controller': 'search',
            'action': 'index',
            'pagesize': 15,
            'apikey': self.AGROPORTAL_API_KEY
        }
        if require_definition:
            params['require_definition'] = 'true'
        query_string = urlencode(params).replace('+', '%20')
        url = f"{url}?{query_string}"
        try:
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()

            results = []
            collection = data.get('collection', [])[:n_results]

            for item in collection:
                label = self._get_agroportal_label(item)

                description = self._get_agroportal_description(item)

                result_dict = {
                    'label': label,
                    '@id': item.get('@id'),
                    'description': description
                }
                results.append(result_dict)

            return results

        except requests.exceptions.RequestException as e:
            print(f"Error making request: {e}")
            return []
        except (KeyError, IndexError, TypeError) as e:
            print(f"Error processing response: {e}")
            return []


    def search(self, term):
        broader_results = self.search_agroportal_term(term, n_results=2, require_definition=False)
        specific_results = self.search_agroportal_term(term, n_results=5, require_definition=True)
        return self.merge_results_lists(broader_results, specific_results)

