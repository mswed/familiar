import os
from familiar.supervisor import Supervisor
from multiprocessing import set_start_method
from familiar.loader import Loader


def main():
    python_path = os.environ.get("PYTHONPATH")
    print("PYTHONPATH:", python_path)
    # We spawn processes to expose the expected behavior in the container
    # i.e. each process is its own thing and not a copy of the original
    set_start_method("spawn")
    loader = Loader()
    loader.load_recipes()
    loader.process_recipes()
    recipes = loader.recipes
    # recipes = [
    #     ComponentRecipe(
    #         name="listener", target=Listener.as_process, config={}, required=True
    #     ),
    #     # ComponentRecipe(
    #     #     name="FlakyRTError",
    #     #     target=Flaky.as_process,
    #     #     config=Config(fail_after=5),
    #     #     required=False,
    #     # ),
    # ]
    s = Supervisor(recipes)
    s.run()


if __name__ == "__main__":
    main()
