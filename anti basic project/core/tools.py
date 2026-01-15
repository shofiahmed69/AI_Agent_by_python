import os
import requests
from duckduckgo_search import DDGS
def search_web(query: str, max_results: int = 3) -> str:
    """Uses DuckDuckGo to search the web."""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
            if not results:
                return "No results found."
            formatted_results = []
            for result in results:
                formatted_results.append(f"Title: {result['title']}\nLink: {result['href']}\nSnippet: {result['body']}")
            return "\n\n".join(formatted_results)
    except Exception as e:
        return f"Error performing search: {str(e)}"

def get_weather(location: str) -> str:
    """Fetches weather using wttr.in (simpler than OpenWeatherMap for this use case)."""
    try:
        # format j1 returns JSON
        url = f"https://wttr.in/{location}?format=j1" 
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            current = data['current_condition'][0]
            desc = current['weatherDesc'][0]['value']
            temp = current['temp_C']
            humidity = current['humidity']
            wind = current['windspeedKmph']
            return f"Current weather in {location}: {desc}, {temp}°C, Humidity: {humidity}%, Wind: {wind} km/h"
        else:
            return "Could not fetch weather data."
    except Exception as e:
        return f"Error fetching weather: {str(e)}"

         

import wikipedia

def search_wikipedia(query: str) -> str:
    """Searches Wikipedia for the given query."""
    try:
        # Search for titles
        search_results = wikipedia.search(query)
        if not search_results:
            return "No Wikipedia pages found."
        
        # Get summary of first result
        summary = wikipedia.summary(search_results[0], sentences=3)
        return f"Wikipedia Summary for {search_results[0]}:\n{summary}\n\nLink: {wikipedia.page(search_results[0]).url}"
    except wikipedia.exceptions.DisambiguationError as e:
        return f"Query is ambiguous. Options: {e.options[:5]}"
    except wikipedia.exceptions.PageError:
        return "Page not found."
    except Exception as e:
        return f"Error searching Wikipedia: {str(e)}"

