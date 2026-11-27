import os 
from typing import List
from langchain.tools import tool
from dotenv import load_dotenv

from utils.place_info_search import GeoapifyPlaceSearchTool, TavilyPlaceSearchTool

class PlaceSearchTool:
    def __init__(self):
        load_dotenv()

        self.geo_api_key = os.environ.get("GEOAPIFY_API_KEY")
        self.tavily_api_key = os.environ.get("TAVILY_API_KEY")

        if not self.geo_api_key:
            raise ValueError("GEOAPIFY_API_KEY is missing")

        if not self.tavily_api_key:
            raise ValueError("TAVILY_API_KEY is missing")

        self.geo = GeoapifyPlaceSearchTool(api_key=self.geo_api_key)
        self.tavily = TavilyPlaceSearchTool()
        self.place_search_tool_list = self._setup_tools()

    def _with_fallback(self, label: str, place: str, primary, fallback) -> str:
        """Try Geoapify first; on error or empty result, fall back to Tavily."""
        try:
            result = primary(place)
            if result:
                return f"Following are the {label} of {place} (from OpenStreetMap/Geoapify):\n{result}"
            reason = "no results"
        except Exception as e:
            reason = str(e)
        return (
            f"Geoapify could not find details ({reason}).\n"
            f"Following are the {label} of {place} (from web search): {fallback(place)}"
        )

    def _setup_tools(self) -> List:
        @tool
        def search_attractions(place: str) -> str:
            """Search attractions of a place"""
            return self._with_fallback(
                "attractions", place, self.geo.search_attractions, self.tavily.tavily_search_attractions
            )

        @tool
        def search_restaurants(place: str) -> str:
            """Search restaurants of a place"""
            return self._with_fallback(
                "restaurants", place, self.geo.search_restaurants, self.tavily.tavily_search_restaurants
            )

        @tool
        def search_activities(place: str) -> str:
            """Search activities of a place"""
            return self._with_fallback(
                "activities", place, self.geo.search_activity, self.tavily.tavily_search_activity
            )

        @tool
        def search_transportation(place: str) -> str:
            """Search transportation options of a place"""
            return self._with_fallback(
                "transportation options", place, self.geo.search_transportation,
                self.tavily.tavily_search_transportation,
            )

        return [search_attractions, search_restaurants, search_activities, search_transportation]