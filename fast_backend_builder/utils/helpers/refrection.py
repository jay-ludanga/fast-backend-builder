import importlib
import pkgutil
import inspect

from tortoise import Tortoise

from fast_backend_builder.crud.gql_controller import GQLBaseCRUD

def get_controller_by_model_name(model_name, controllers_package="modules"):
    controller_name = f"{model_name}Controller"

    package = importlib.import_module(controllers_package)

    for module_info in pkgutil.walk_packages(
        package.__path__,
        package.__name__ + "."
    ):
        module = importlib.import_module(module_info.name)

        controller_class = getattr(module, controller_name, None)

        if (
            inspect.isclass(controller_class)
            and issubclass(controller_class, GQLBaseCRUD)
            and controller_class is not GQLBaseCRUD
        ):
            return controller_class

    raise ValueError(
        f"Controller '{controller_name}' not found "
        f"inside package '{controllers_package}'"
    )

def get_model_by_name(model_name: str):
    for app_models in Tortoise.apps.values():
        model = app_models.get(model_name)

        if model:
            return model

    raise ValueError(
        f"Model '{model_name}' not found"
    )