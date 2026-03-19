# SPDX-License-Identifier: BSD-3-Clause
from __future__ import annotations

import dataclasses
import sys

if sys.version_info >= (3, 10):
    from typing import TypeAlias
else:
    from typing_extensions import TypeAlias


MAX_TOPIC_LENGTH = 65535


@dataclasses.dataclass(frozen=True)
class Wildcard:
    """MQTT wildcard that can be subscribed to, but not published to.

    A wildcard is similar to a topic, but can optionally contain ``+`` and ``#``
    placeholders. You can access the ``value`` attribute directly to perform ``str``
    operations on a wildcard.

    Args:
        value: The wildcard string.

    Attributes:
        value: The wildcard string.
    """

    value: str

    def __str__(self) -> str:
        return self.value

    def __post_init__(self) -> None:
        """Validate the wildcard."""
        if not isinstance(self.value, str):
            msg = "Wildcard must be of type str"
            raise TypeError(msg)
        if (
            len(self.value) == 0
            or len(self.value) > MAX_TOPIC_LENGTH
            or "#/" in self.value
            or any(
                "+" in level or "#" in level
                for level in self.value.split("/")
                if len(level) > 1
            )
        ):
            msg = f"Invalid wildcard: {self.value}"
            raise ValueError(msg)


WildcardLike: TypeAlias = "str | Wildcard"


@dataclasses.dataclass(frozen=True)
class Topic(Wildcard):
    """MQTT topic that can be published and subscribed to.

    Args:
        value: The topic string.

    Attributes:
        value: The topic string.
    """

    def __post_init__(self) -> None:
        """Validate the topic."""
        # Call parent's __post_init__ for basic validation
        super().__post_init__()
        
        # Topics cannot contain wildcards
        if "+" in self.value or "#" in self.value:
            msg = f"Invalid topic: {self.value}"
            raise ValueError(msg)

    def matches(self, wildcard: WildcardLike) -> bool:
        """Check if the topic matches a given wildcard.

        Args:
            wildcard: The wildcard to match against.

        Returns:
            True if the topic matches the wildcard, False otherwise.
        """
        if isinstance(wildcard, str):
            wildcard = Wildcard(wildcard)
        
        topic_levels = self.value.split("/")
        wildcard_levels = wildcard.value.split("/")
        
        # Check if wildcard contains # - if so, it must be at the end
        if "#" in wildcard_levels:
            # Find the position of #
            hash_pos = wildcard_levels.index("#")
            # Everything before # must match
            for i in range(hash_pos):
                if i >= len(topic_levels):
                    return False
                if wildcard_levels[i] != "+" and wildcard_levels[i] != topic_levels[i]:
                    return False
            return True
        
        # No # in wildcard - lengths must match exactly
        if len(topic_levels) != len(wildcard_levels):
            return False
        
        # Check each level
        for topic_level, wildcard_level in zip(topic_levels, wildcard_levels):
            if wildcard_level != "+" and wildcard_level != topic_level:
                return False
        
        return True


TopicLike: TypeAlias = "str | Topic"
