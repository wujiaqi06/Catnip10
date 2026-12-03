#!/usr/bin/env python3
"""Canonical weighted split keys for the small Newick controls in Catnip10."""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Node:
    label: str = ""
    length: float | None = None
    children: list["Node"] = field(default_factory=list)


class NewickParser:
    def __init__(self, text: str):
        self.text = text.strip()
        self.pos = 0

    def parse(self) -> Node:
        node = self._subtree()
        self._space()
        if self._peek() == ";":
            self.pos += 1
        self._space()
        if self.pos != len(self.text):
            raise ValueError(f"Unexpected Newick content at position {self.pos}")
        # Validate terminal identities before callers normalize them to sets.
        tip_set(node)
        return node

    def _subtree(self) -> Node:
        self._space()
        children: list[Node] = []
        if self._peek() == "(":
            self.pos += 1
            while True:
                children.append(self._subtree())
                self._space()
                token = self._peek()
                if token == ",":
                    self.pos += 1
                    continue
                if token == ")":
                    self.pos += 1
                    break
                raise ValueError(f"Expected ',' or ')' at position {self.pos}")
        label = self._token(stop={":", ",", ")", ";"})
        length = None
        self._space()
        if self._peek() == ":":
            self.pos += 1
            raw = self._token(stop={",", ")", ";"})
            length = float(raw)
        return Node(label=label, length=length, children=children)

    def _token(self, stop: set[str]) -> str:
        self._space()
        start = self.pos
        while self.pos < len(self.text):
            char = self.text[self.pos]
            if char in stop or char.isspace():
                break
            self.pos += 1
        return self.text[start:self.pos]

    def _space(self) -> None:
        while self.pos < len(self.text) and self.text[self.pos].isspace():
            self.pos += 1

    def _peek(self) -> str:
        return self.text[self.pos] if self.pos < len(self.text) else ""


def tip_set(node: Node) -> set[str]:
    """Collect tips without allowing set normalization to hide repeated labels."""
    tips: set[str] = set()
    pending = [node]
    while pending:
        current = pending.pop()
        if current.children:
            pending.extend(reversed(current.children))
            continue
        if not current.label or not current.label.strip():
            raise ValueError("A terminal node has no label")
        if current.label in tips:
            raise ValueError(f"Duplicate terminal taxon label: {current.label!r}")
        tips.add(current.label)
    return tips


def canonical_split(side: set[str], all_tips: set[str]) -> str:
    other = all_tips - side
    left = tuple(sorted(side))
    right = tuple(sorted(other))
    if (len(right), right) < (len(left), left):
        left, right = right, left
    return f"{','.join(left)}||{','.join(right)}"


def weighted_splits(root: Node) -> dict[str, float]:
    all_tips = tip_set(root)
    result: dict[str, float] = {}

    def visit(node: Node, is_root: bool = False) -> None:
        if not is_root:
            if node.length is None:
                raise ValueError(f"Edge leading to {node.label or '<internal>'} has no length")
            key = canonical_split(tip_set(node), all_tips)
            if key in result and abs(result[key] - node.length) > 1e-12:
                raise ValueError(f"Conflicting lengths for split {key}")
            result[key] = node.length
        for child in node.children:
            visit(child)

    visit(root, is_root=True)
    return result


def labeled_splits(root: Node) -> dict[str, tuple[str, float]]:
    all_tips = tip_set(root)
    result: dict[str, tuple[str, float]] = {}

    def visit(node: Node, is_root: bool = False) -> None:
        if not is_root:
            if not node.label:
                raise ValueError("Every benchmark edge must have a child label")
            if node.length is None:
                raise ValueError(f"Edge leading to {node.label} has no length")
            result[node.label] = (canonical_split(tip_set(node), all_tips), node.length)
        for child in node.children:
            visit(child)

    visit(root, is_root=True)
    return result


def read_newick(path: Path) -> Node:
    try:
        return NewickParser(path.read_text(encoding="utf-8")).parse()
    except ValueError as error:
        raise ValueError(f"{path}: {error}") from error


def ordered_topology_signature(node: Node) -> tuple:
    """Return a serialization-sensitive topology signature.

    Internal labels are retained because the benchmark controls freeze them.
    The order of child signatures is deliberately not sorted.
    """

    return (node.label, tuple(ordered_topology_signature(child) for child in node.children))


def display_root_signature(root: Node) -> tuple[tuple[str, ...], ...]:
    """Return the unordered tip partition incident to the display root.

    The display root is the location used to serialize and traverse the
    unrooted tree representation. It is not a biological root and is not part
    of authoritative branch identity. Reordering children around the same
    vertex leaves this signature unchanged; moving the display-root vertex
    changes the incident tip partition.
    """

    tip_set(root)
    if len(root.children) < 2:
        raise ValueError("A display root must have at least two incident subtrees")
    return tuple(sorted(tuple(sorted(tip_set(child))) for child in root.children))


def certify_representation(baseline_path: Path, observed_path: Path) -> dict[str, bool]:
    """Independently certify a representation control against its baseline."""

    baseline = read_newick(baseline_path)
    observed = read_newick(observed_path)
    baseline_splits = weighted_splits(baseline)
    observed_splits = weighted_splits(observed)
    split_lengths_equivalent = set(baseline_splits) == set(observed_splits)
    if split_lengths_equivalent:
        split_lengths_equivalent = all(
            abs(baseline_splits[key] - observed_splits[key]) <= 1e-12
            for key in baseline_splits
        )
    return {
        "serialization_changed": baseline_path.read_text(encoding="utf-8").strip()
        != observed_path.read_text(encoding="utf-8").strip(),
        "child_order_changed": ordered_topology_signature(baseline)
        != ordered_topology_signature(observed),
        "actual_display_root_shift": display_root_signature(baseline)
        != display_root_signature(observed),
        "tips_equivalent": tip_set(baseline) == tip_set(observed),
        "splits_equivalent": set(baseline_splits) == set(observed_splits),
        "split_lengths_equivalent": split_lengths_equivalent,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("newick", type=Path)
    args = parser.parse_args()
    print("edge_label\tcanonical_split_key\tbranch_length")
    for label, (key, length) in sorted(labeled_splits(read_newick(args.newick)).items()):
        print(f"{label}\t{key}\t{length:.15g}")


if __name__ == "__main__":
    main()
