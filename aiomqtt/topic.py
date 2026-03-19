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
        if not isinstance(self.value, str):
            msg = "Topic must be of type str"
            raise TypeError(msg)
        if (
            len(self.value) == 0
            or len(self.value) > MAX_TOPIC_LENGTH
            or "+" in self.value
            or "#" in self.value
        ):
            msg = f"Invalid topic: {self.value}"
            raise ValueError(msg)

    def matches(self, wildcard: WildcardLike) ->bool:
        """Check if the topic matches a given wildcard.

        Args:
            wildcard: The wildcard to match against.

        Returns:
            True if the topic matches the wildcard, False otherwise.
        """
        # Convert wildcard to string if it's a Wildcard object
        if isinstance(wildcard, Wildcard):
            wildcard_str = wildcard.value
        else:
            wildcard_str = wildcard
    
        # Split topic and wildcard into parts
        topic_parts = self.value.split("/")
        wildcard_parts = wildcard_str.split("/")
    
        # Check if wildcard has # (multi-level wildcard)
        if "#" in wildcard_parts:
            # Find the position of #
            hash_index = wildcard_parts.index("#")
        
            # Check the parts before #
            for i in range(hash_index):
                if i >= len(topic_parts):
                    return False
                wc_part = wildcard_parts[i]
                if wc_part != "+" and wc_part != topic_parts[i]:
                    return False
        
            return True
    
        # No multi-level wildcard, the number of parts must match
        if len(topic_parts) != len(wildcard_parts):
            return False
    
        # Check each part
        for i in range(len(wildcard_parts)):
            wc_part = wildcard_parts[i]
            if wc_part != "+" and wc_part != topic_parts[i]:
                return False
    
        return True


TopicLike: TypeAlias = "str | Topic"
