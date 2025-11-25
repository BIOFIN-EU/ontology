#!/usr/bin/env python3


class BaseOntologyPortalSearcher(object):

    def search(self, term):
        raise NotImplementedError("Subclasses should implement this method.")

