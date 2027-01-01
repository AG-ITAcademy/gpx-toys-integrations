from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from hike import choose, brief


class Trip(TypedDict, total=False):
    weather: bool
    result: str


def main():
    # Keep GPX text out of graph state, checkpoint data and node outputs.
    selection=choose()
    graph=StateGraph(Trip)
    graph.add_node("forecast",lambda state: {"result":brief(selection,"langgraph")})
    graph.add_node("local",lambda state: {"result":"Local estimate only"})
    graph.add_conditional_edges(START,lambda state:"forecast" if state["weather"] else "local")
    graph.add_edge("local",END)
    graph.add_edge("forecast",END)
    print(graph.compile().invoke({"weather":selection[0]})["result"])


if __name__=="__main__":
    main()
