import os
import requests
from langchain_tavily import TavilySearch

GEOAPIFY_BASE = "https://api.geoapify.com"

class GeoapifyPlaceSearchTool:
    CATEGORIES = {
        "attractions": "tourism.sights,natural,heritage,entertainment.culture,tourism.attraction",
        "restaurants": "catering.restaurant,catering.cafe,catering.fast_food",
        "activities": "entertainment,leisure,sport,activity",
        "transportation": "public_transport,rental.car,rental.bicycle",
    }

    def __init__(self, api_key:str, radius_m:int=10000, limit:int=10):
        if not api_key:
            raise ValueError("GEOAPIFY_API_KEY is missing")
        self.api_key =  api_key
        self.radius_m = radius_m
        self.limit = limit

    def _geocode(self, place:str):
        r = requests.get(
            f"{GEOAPIFY_BASE}/v1/geocode/search",
            params={"text": place, "limit": 1, "apiKey": self.api_key},
            timeout=15
        )
        r.raise_for_status()
        feats = r.json().get("features", [])
        if not feats:
            raise ValueError(f"Could not geocode '{place}'")
        p = feats[0]["properties"]
        return p["lon"], p["lat"]

    def _search(self, place: str, categories: str) -> str:
        lon, lat = self._geocode(place)
        r = requests.get(
            f"{GEOAPIFY_BASE}/v2/places",
            params={
                "categories": categories,
                "filter": f"circle:{lon},{lat},{self.radius_m}",
                "bias": f"proximity:{lon},{lat}",
                "limit": self.limit,
                "apiKey": self.api_key,
            },
            timeout=15,
        )
        r.raise_for_status()
        lines = []
        for f in r.json().get("features", []):
            p = f["properties"]
            name = p.get("name")
            if not name:   # skip unnamed OSM objects
                continue
            parts = [name]
            if p.get("formatted"):
                parts.append(p["formatted"])
            if p.get("opening_hours"):
                parts.append(f"hours: {p['opening_hours']}")
            if p.get("website"):
                parts.append(p["website"])
            lines.append(" | ".join(parts))
        if not lines:
            raise ValueError(f"No results for '{place}'")
        return "\n".join(lines)

    def search_attractions(self, place: str) -> str:
        return self._search(place, self.CATEGORIES["attractions"])

    def search_restaurants(self, place: str) -> str:
        return self._search(place, self.CATEGORIES["restaurants"])

    def search_activity(self, place: str) -> str:
        return self._search(place, self.CATEGORIES["activities"])

    def search_transportation(self, place: str) -> str:
        return self._search(place, self.CATEGORIES["transportation"])


# class TavilyPlaceSearchTool:
#     """Web-search fallback (unchanged behaviour, one shared client)."""

#     def __init__(self):
#         self.tool = TavilySearch(topic="general", include_answer="advanced")

#     def _ask(self, query: str):
#         result = self.tool.invoke({"query": query})
#         if isinstance(result, dict) and result.get("answer"):
#             return result["answer"]
#         return result

#     def tavily_search_attractions(self, place: str):
#         return self._ask(f"top attractive places in and around {place}")

#     def tavily_search_restaurants(self, place: str):
#         return self._ask(f"what are the top 10 restaurants and eateries in and around {place}.")

#     def tavily_search_activity(self, place: str):
#         return self._ask(f"activities in and around {place}")

#     def tavily_search_transportation(self, place: str):
#         return self._ask(f"What are the different modes of transportations available in {place}")


class TavilyPlaceSearchTool:
    def __init__(self):
        pass

    def tavily_search_attractions(self, place: str) -> dict:
        """
        Searches for attractions in the specified place using TavilySearch.
        """
        tavily_tool = TavilySearch(topic="general", include_answer="advanced")
        result = tavily_tool.invoke({"query": f"top attractive places in and around {place}"})
        if isinstance(result, dict) and result.get("answer"):
            return result["answer"]
        return result
    
    def tavily_search_restaurants(self, place: str) -> dict:
        """
        Searches for available restaurants in the specified place using TavilySearch.
        """
        tavily_tool = TavilySearch(topic="general", include_answer="advanced")
        result = tavily_tool.invoke({"query": f"what are the top 10 restaurants and eateries in and around {place}."})
        if isinstance(result, dict) and result.get("answer"):
            return result["answer"]
        return result
    
    def tavily_search_activity(self, place: str) -> dict:
        """
        Searches for popular activities in the specified place using TavilySearch.
        """
        tavily_tool = TavilySearch(topic="general", include_answer="advanced")
        result = tavily_tool.invoke({"query": f"activities in and around {place}"})
        if isinstance(result, dict) and result.get("answer"):
            return result["answer"]
        return result

    def tavily_search_transportation(self, place: str) -> dict:
        """
        Searches for available modes of transportation in the specified place using TavilySearch.
        """
        tavily_tool = TavilySearch(topic="general", include_answer="advanced")
        result = tavily_tool.invoke({"query": f"What are the different modes of transportations available in {place}"})
        if isinstance(result, dict) and result.get("answer"):
            return result["answer"]
        return result
    