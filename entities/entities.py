from dataclasses import dataclass, fields


@dataclass
class Entity:
    def parent(self, obj: 'Entity') -> 'Entity':
        """
        Exract a parent class from a subclass of Entity
        :param obj: The parent class
        :return: An instance of the parent class
        """
        return obj(**{f.name: getattr(self, f.name) for f in fields(obj)})

