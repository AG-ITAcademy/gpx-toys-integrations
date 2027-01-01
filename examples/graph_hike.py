from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from hike import choose, brief


class Trip(TypedDict, total=False):
    selection: tuple
    result: str


graph = StateGraph(Trip)
graph.add_node("pick",lambda state: {"selection":choose()})
graph.add_node("forecast",lambda state: {"result":brief(state["selection"],"langgraph")})
graph.add_node("local",lambda state: {"result":"Local estimate only"})
graph.add_edge(START,"pick")
graph.add_conditional_edges("pick",lambda state:"forecast" if state["selection"][0] else "local")
graph.add_edge("local",END)
graph.add_edge("forecast",END)
if __name__=="__main__":
    print(graph.compile().invoke({})["result"])
