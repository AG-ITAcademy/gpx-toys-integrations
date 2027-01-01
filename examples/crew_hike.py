from crewai.tools import tool
from hike import choose, brief


@tool("plan_hike")
def plan_hike() -> str:
    """Choose a local track by distance. The operator controls the weather prompt."""
    return brief(choose(),"crewai")


if __name__=="__main__":
    print(plan_hike.run())
