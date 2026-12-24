from enum import Enum
from queue import Queue
from typing import Any, Generic, Literal, TypeVar


class State(str, Enum):
    ON = "ON"
    OFF = "OFF"


class Pulse(str, Enum):
    HIGH = "HIGH"
    LOW = "LOW"


T = TypeVar("T", bound=tuple[str, str, Pulse])


class CountingQueue(Queue, Generic[T]):
    def __init__(self, maxsize: int = 0, early_exit: bool = False) -> None:
        super().__init__(maxsize)
        self.low_count = 0
        self.high_count = 0
        self.early_exit = early_exit

    def put(self, item: T) -> None:
        super().put(item)
        if item[2] == Pulse.LOW:
            self.low_count += 1
        elif item[2] == Pulse.HIGH:
            self.high_count += 1
        else:
            raise ValueError("Invalid pulse")
        if self.early_exit and item[1] == "rx" and item[2] == Pulse.LOW:
            print("Early exit")
            raise StopIteration()


class Node:
    def __init__(self, name: str) -> None:
        self.name = name
        self.inputs: dict[str, Pulse] = {}
        self.output: list[Node] = []

    def add_input(self, node: "Node") -> None:
        self.inputs[node.name] = Pulse.LOW

    def add_output(self, node: "Node") -> None:
        self.output.append(node)

    def __str__(self) -> str:
        return f"{self.name}: {[inp for inp in self.inputs.keys()]} -> {[out.name for out in self.output]}"

    def process_signal(self, signals: Queue, from_node: str, pulse: Pulse) -> None:
        return


class Broadcaster(Node):
    def __init__(self) -> None:
        super().__init__("broadcaster")

    def process_signal(self, signals: Queue, from_node: str, pulse: Pulse) -> None:
        for node in self.output:
            signals.put((self.name, node.name, pulse))


class FlipFlop(Node):
    def __init__(self, name: str) -> None:
        super().__init__(name)
        self.state = State.OFF

    def process_signal(self, signals: Queue, from_node: str, pulse: Pulse) -> None:
        if pulse == Pulse.HIGH:
            return
        elif pulse == Pulse.LOW:
            if self.state == State.OFF:
                self.state = State.ON
                for node in self.output:
                    signals.put((self.name, node.name, Pulse.HIGH))
            elif self.state == State.ON:
                self.state = State.OFF
                for node in self.output:
                    signals.put((self.name, node.name, Pulse.LOW))
            else:
                raise ValueError("Invalid state")
        else:
            raise ValueError("Invalid pulse")

    def __str__(self) -> str:
        return "%" + super().__str__()


class Conjuction(Node):
    def __init__(self, name: str) -> None:
        super().__init__(name)

    def process_signal(self, signals: Queue, from_node: str, pulse: Pulse) -> None:
        self.inputs[from_node] = pulse
        if all(Pulse.HIGH == pulse for pulse in self.inputs.values()):
            for node in self.output:
                signals.put((self.name, node.name, Pulse.LOW))
        else:
            for node in self.output:
                signals.put((self.name, node.name, Pulse.HIGH))

    def __str__(self) -> str:
        return "&" + super().__str__()


def get_nodes(lines: list[str]) -> dict[str, Node]:
    nodes: dict[str, Node] = {}
    for line in lines:
        line = line.strip()
        node, _ = line.split(" -> ")
        if node == "broadcaster":
            nodes["broadcaster"] = Broadcaster()
            continue

        type, name = node[0], node[1:]
        if type == "&":
            nodes[name] = Conjuction(name)
        elif type == "%":
            nodes[name] = FlipFlop(name)
        else:
            raise ValueError("Invalid node type", type)
    return nodes


def attach_outputs(nodes: dict[str, Node], lines: list[str]) -> None:
    for line in lines:
        line = line.strip()
        node, outputs = line.split(" -> ")
        name = node[1:]
        for output in outputs.split(", "):
            if node == "broadcaster":
                nodes["broadcaster"].add_output(nodes[output])
                nodes[output].add_input(nodes["broadcaster"])
            else:
                n = nodes.setdefault(output, Node(output))
                nodes[name].add_output(n)
                nodes[output].add_input(nodes[name])


def press_button(
    nodes: dict[str, Node], iterations: int, early_exit: bool = False
) -> CountingQueue:
    signals: CountingQueue[tuple[str, str, Pulse]] = CountingQueue(early_exit=early_exit)
    for i in range(iterations):
        try:
            signals.put(("", "broadcaster", Pulse.LOW))

            while not signals.empty():
                from_node, to_node, pulse = signals.get()
                nodes[to_node].process_signal(signals, from_node, pulse)
        except StopIteration:
            print(i)
            break
    return signals


def main():
    with open("day20/input.txt") as f:
        lines = f.readlines()

    nodes = get_nodes(lines)
    attach_outputs(nodes, lines)

    signals = press_button(nodes, 1_000)

    print("Part 1:", signals.low_count * signals.high_count)

    nodes = get_nodes(lines)
    attach_outputs(nodes, lines)
    signals = press_button(nodes, 10_000_000, True)


if __name__ == "__main__":
    main()
