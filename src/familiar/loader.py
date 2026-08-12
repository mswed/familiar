import yaml
from importlib import import_module
from pprint import pprint
from familiar.lifecycle import ComponentRecipe


class Loader:
    def __init__(self) -> None:
        self.raw_recipes = []
        self.recipes = []

    def load_recipes(self):
        with open("/home/mswed/Documents/coding/familiar/recipes.yml", "r") as f:
            data = yaml.safe_load(f)
            for r in data["recipes"]:
                self.raw_recipes.append(r)

    def process_recipes(self):
        for rr in self.raw_recipes:
            module = import_module(rr.get("path"))
            target = getattr(module, rr.get("module"))
            conf = getattr(module, "Config")
            print("Conf is", conf)
            print("loading:", module)
            print("config data is", rr.get("config"))
            config = module.Config(**rr.get("config"))

            recipe = ComponentRecipe(
                name=rr.get("name"),
                target=target.as_process,
                config=config,
                required=rr.get("required"),
            )

            self.recipes.append(recipe)
