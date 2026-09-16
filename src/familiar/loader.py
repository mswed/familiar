from collections import defaultdict
import os
import yaml
import re
from importlib import import_module
from pprint import pprint
from loguru import logger
from familiar.database import Database
from familiar.lifecycle import ComponentRecipe


class Loader:
    def __init__(self) -> None:
        self.raw_recipes = []
        self.recipes: list[ComponentRecipe] = []
        self._db = Database()

    def load_recipes(self):
        with open("/home/mswed/Documents/coding/familiar/recipes.yml", "r") as f:
            data = yaml.safe_load(f)
            for r in data["recipes"]:
                self.raw_recipes.append(r)

    def process_recipes(self):
        for rr in self.raw_recipes:
            module = import_module(rr.get("path"))
            component = getattr(module, rr.get("class"))
            resolved_config = {
                k: self._resolve_env_var(v) for k, v in rr.get("config", {}).items()
            }
            config = component.Config(**resolved_config)
            try:
                handles = component.handles
            except AttributeError:
                logger.info(f"{component} is set to handle all")
                handles = []

            recipe = ComponentRecipe(
                name=rr.get("name"),
                target=component.as_process,
                config=config,
                handles=handles,
                required=rr.get("required"),
            )

            self.recipes.append(recipe)

    def build_interest_map(self):
        self._db.clear_all_interests()
        for recipe in self.recipes:
            for interest in recipe.handles:
                self._db.create_interest(
                    interest.event_type, interest.attribute_name, recipe.name
                )

        self._db.get_all_interests()

    def _resolve_env_var(self, value):
        if isinstance(value, str):
            # When we have a string we try to replace the placeholder with an actual value
            return re.sub(
                r"\$\{(\w+)}", lambda m: os.environ.get(m.group(1), ""), value
            )
        # When we have anything other than a string we just return it
        return value
