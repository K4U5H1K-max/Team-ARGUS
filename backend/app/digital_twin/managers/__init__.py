"""
Digital Twin Entity Managers.

Managers are responsible for coordinating mutations to the Domain Entities.
They retrieve the entity from the Store, call the domain logic to mutate it,
and save it back to the Store. They never handle API requests directly.
"""
