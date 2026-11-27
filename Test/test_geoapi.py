from dotenv import load_dotenv
import os
load_dotenv()
from utils.place_info_search import GeoapifyPlaceSearchTool

geo = GeoapifyPlaceSearchTool(os.environ["GEOAPIFY_API_KEY"])
print(geo.search_attractions("Ella, Sri Lanka"))