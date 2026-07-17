"""
Digital Twin Projection Layer.

Provides optimized, read-only representations (CQRS Read Models) of the Digital Twin.
These projections aggregate related entities (e.g. a Zone and its nested Sensors/Workers)
into single cohesive models for REST APIs, WebSockets, and downstream subsystems.
"""
