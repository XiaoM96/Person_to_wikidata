# This file makes the app directory a Python package
import importlib

person_to_wikidata_ui = importlib.import_module("app.person-to-wikidata-ui")
app = person_to_wikidata_ui.app

__all__ = ["app"]
